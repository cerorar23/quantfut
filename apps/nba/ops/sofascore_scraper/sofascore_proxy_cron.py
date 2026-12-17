"""Allocate SofaScore's proxy budgets across its two daily cron slots."""

import argparse
import calendar
import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

UTC = timezone.utc
SERVER_TZ = ZoneInfo("Europe/Berlin")
ROLLOUT = datetime(2026, 11, 17, tzinfo=UTC)
NBA_CREDITOS = 30  # tope por pasada: 2 páginas de calendario y 2 peticiones por partido nuevo


@dataclass(frozen=True)
class Proxy:
    name: str
    quota: int
    unit: int
    budget_key: str
    rollout_used: int


PROXIES = (
    Proxy("scrapedo", 1000, 1, "MONTHLY_BUDGET", 500),
    Proxy("zenrows", 5000, 1, "MONTHLY_BUDGET", 500),
    Proxy("scrapfly", 1000, 25, "TOTAL_BUDGET", 100),
)


def month_at(anchor, offset):
    year, month = divmod(anchor.year * 12 + anchor.month - 1 + offset, 12)
    month += 1
    return anchor.replace(year=year, month=month, day=min(anchor.day, calendar.monthrange(year, month)[1]))


def billing_period(anchor, now):
    distance = (now.year - anchor.year) * 12 + now.month - anchor.month
    start = month_at(anchor, distance)
    if start > now:
        distance -= 1
        start = month_at(anchor, distance)
    return start, month_at(anchor, distance + 1)


def cron_slots(start, cutoff):
    day = start.astimezone(SERVER_TZ).date()
    last = cutoff.astimezone(SERVER_TZ).date()
    while day <= last:
        for hour in (6, 18):
            slot = datetime.combine(day, time(hour, 30), SERVER_TZ).astimezone(UTC)
            if start <= slot < cutoff:
                yield slot
        day += timedelta(days=1)


def shared_reserve(proxy, start, cutoff):
    if proxy.name == "zenrows":
        # NBA can consume 30 credits on each UTC date touched by the billing period.
        return 30 * ((cutoff.date() - start.date()).days + 1)
    if proxy.name == "scrapfly":
        # The panel showed 593 spent while the SofaScore ledger accounted for 100.
        return 500
    return 1


def allocation(proxy, anchor, now):
    start, cutoff = billing_period(anchor, now)
    first = max(start, ROLLOUT)
    slots = list(cron_slots(first, cutoff))
    released_slots = sum(slot <= now for slot in slots)
    baseline = proxy.rollout_used if start < ROLLOUT else 0
    target = proxy.quota - shared_reserve(proxy, start, cutoff)
    remaining_budget = max(0, target - baseline)
    released = remaining_budget * released_slots // len(slots) if slots else 0
    return start, cutoff, baseline + released, len(slots) - released_slots


def accounted(data_dir, proxy, start):
    path = data_dir / ".meta" / f"{proxy.name}.sqlite"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
        return db.execute(
            "SELECT COALESCE(SUM(COALESCE(cost, reserve)), 0) FROM requests WHERE created >= ?",
            (start.timestamp(),),
        ).fetchone()[0]


def scrapedo_balance():
    # The provider's account check is free. Print no response or credentials on error.
    command = [sys.executable, "-m", "sofascore_scraper.client.scrapedo", "status", "--remote"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15, check=True)
        account = json.loads(result.stdout.splitlines()[-1])["account"]
        balance = account.get("RemainingMonthlyRequest")
        if account.get("IsActive") and type(balance) is int and balance >= 0:
            return balance
    except (subprocess.SubprocessError, IndexError, KeyError, ValueError):
        pass
    print("Scrape.do: no se pudo comprobar el saldo remoto, se usa el libro local", flush=True)
    return None


def plan(settings, now, *, check_remote=False):
    data_dir = Path(settings.storage.data_dir).resolve()
    quotas = {}
    for proxy in PROXIES:
        config = getattr(settings, proxy.name)
        anchor = datetime.fromisoformat(config.cycle_start).astimezone(UTC)
        start, cutoff, ceiling, slots_left = allocation(proxy, anchor, now)
        used = accounted(data_dir, proxy, start)
        if proxy.name == "scrapedo" and check_remote and ceiling > used and config.enabled:
            balance = scrapedo_balance()
            if balance is not None:
                ceiling = min(ceiling, used + balance)
        quotas[proxy.name] = (start, cutoff, ceiling, slots_left, config.enabled)
    return data_dir, quotas


def phase_environment(data_dir, quotas, *, tennis, limit=None):
    environment = os.environ.copy()
    today = datetime.combine(datetime.now(UTC).date(), time(), UTC)
    order = []
    report = {}
    for proxy in PROXIES:
        start, cutoff, ceiling, slots_left, enabled = quotas[proxy.name]
        used = accounted(data_dir, proxy, start)
        available = max(0, ceiling - used) if enabled else 0
        if tennis:
            available //= 3
        if limit is not None:
            available = min(available, max(0, limit))
        available = available // proxy.unit * proxy.unit
        if limit is not None:
            limit -= available
        prefix = f"SOFASCORE_{proxy.name.upper()}__"
        environment[prefix + proxy.budget_key] = str(used + available)
        # A cut can split a UTC day. Include the previous cycle's spend that day.
        environment[prefix + "DAILY_BUDGET"] = str(accounted(data_dir, proxy, today) + available)
        if available:
            order.append((slots_left >= 2, cutoff if slots_left < 2 else None, proxy.name))
        report[proxy.name] = {
            "available": available,
            "booked": used,
            "cutoff_utc": cutoff.isoformat(),
            "slots_left": slots_left,
        }
    normal_rank = {proxy.name: rank for rank, proxy in enumerate(PROXIES)}
    order.sort(key=lambda entry: (*entry[:2], normal_rank[entry[2]]))
    environment["QF_SOFASCORE_PROXY_ORDER"] = ",".join(entry[2] for entry in order)
    environment["SOFASCORE_ZENROWS__PREMIUM_ON_FAILURE"] = "false"
    environment["SOFASCORE_SCRAPEDO__SUPER_ON_FAILURE"] = "false"
    report["order"] = [entry[2] for entry in order]
    return environment, report


def run_phase(command, data_dir, quotas, *, tennis, dry_run, log=None, limit=None, phase=None):
    environment, report = phase_environment(data_dir, quotas, tennis=tennis, limit=limit)
    print(json.dumps({"phase": phase or ("tenis" if tennis else "sync"), **report}), flush=True)
    if dry_run:
        return 0
    deadline = min(value[1] for value in quotas.values())
    seconds = int((deadline - datetime.now(UTC)).total_seconds()) - 60
    if seconds <= 0:
        print("La pasada coincide con un corte de facturación", flush=True)
        return 3
    bounded = ["timeout", "--kill-after=15s", f"{seconds}s", "/usr/bin/nice", "-n", "10", *command]
    return subprocess.run(
        bounded, env=environment, stdout=log, stderr=subprocess.STDOUT if log else None, check=False
    ).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--at", type=datetime.fromisoformat, help="Fecha ISO con zona para ensayos")
    args = parser.parse_args()
    if args.at and (not args.dry_run or args.at.tzinfo is None):
        parser.error("--at requiere --dry-run y una zona horaria")

    from sofascore_scraper.config import loader

    now = args.at.astimezone(UTC) if args.at else datetime.now(UTC)
    data_dir, quotas = plan(loader.active_settings(), now, check_remote=not args.dry_run)
    tennis = [sys.executable, "scripts/sofascore_tennis_sync.py"]
    print(f"{now.isoformat()} inicio de pasada SofaScore", flush=True)
    # NBA primero y con tope propio: detrás de las ligas de fútbol el cupo ya estaba agotado y no se actualizaba desde el 6-nov.
    nba = [sys.executable, "scripts/sofascore_nba_reciente.py"]
    nba_rc = run_phase(nba, data_dir, quotas, tennis=False, dry_run=args.dry_run, limit=NBA_CREDITOS, phase="nba")
    if args.dry_run:
        tennis_rc = run_phase(tennis, data_dir, quotas, tennis=True, dry_run=True)
    else:
        with open("logs/cron_tennis_sync.log", "a", encoding="utf-8") as log:
            tennis_rc = run_phase(tennis, data_dir, quotas, tennis=True, dry_run=False, log=log)
    sync = [sys.executable, "main.py", "--quiet", "--wait", "600", "sync"]
    sync_rc = run_phase(sync, data_dir, quotas, tennis=False, dry_run=args.dry_run)
    print(json.dumps({"nba_exit": nba_rc, "tennis_exit": tennis_rc, "sync_exit": sync_rc}), flush=True)
    return sync_rc or tennis_rc or nba_rc


if __name__ == "__main__":
    sys.exit(main())
