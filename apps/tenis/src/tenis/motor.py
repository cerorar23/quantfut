"""Motor de inferencia y sellado programado de tenis v2 (plan §H.1, §H.3, §C.6).

Reglas operativas estrictas:
1. El motor NUNCA entrena en producción: infiere desde artefactos congelados (`artefacto_activo`).
2. Corte fijo: `corte = T_ref - 60 min`, con `T_ref` = inicio programado más temprano conocido.
3. Sellado estricto antes del saque: si `ahora >= T_ref`, el partido se omite y se emite alerta `sello_tardio`.
4. El motor solo sella dentro de la ventana operativa `[T_ref - 60 min, T_ref)` (o con corte fijo en modo ensayo).
5. El modelo generativo (filtro, Ŝ y su entrenamiento) nunca ve cuotas. Si el artefacto trae `capa_mercado` (2.3, decisión del titular
   del 24-dic-2026), el precio de PropLine recibido antes del corte sustituye a π DESPUÉS del modelo; sin precio se sella con π propio.
   El consenso usado se anota siempre en `referencia_mercado` y π propio en `entradas.pi_modelo`.
6. Sellado todo o nada por partido (ganador, sets, hándicaps, totales, tiebreak).
"""
from __future__ import annotations

import argparse
import json
import logging
import math
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from tenis import alertas
from tenis.alertas import enviar_alerta
from tenis.modelo import capa_edad, capa_juegos, capa_mercado
from tenis.inferencia import inferir
from tenis.modelo.datos import FORMATOS
from tenis.modelo.hiperparametros import huella
from tenis.modelo.union import sigma_m, unir
from tenis.sellado import ErrorSellado, SelloTardioError, redondear_distribucion, sellar_pronostico
from tenis.simulador.formato import Formato
from tenis.simulador.mezcla import distribucion_mezclada
from tenis.simulador.salida import a_contrato

log = logging.getLogger(__name__)
UTC = timezone.utc
# Motivos por los que un partido no se pronostica y que son lo normal en el circuito (datos que llegan tarde, superficie o formato
# que no se conocen, partidos por equipos): se registran en el log y se cuentan, pero no merecen un aviso al canal operativo.
MOTIVOS_ESPERADOS = frozenset({"excluido_o_equipos", "superficie_desconocida", "formato_desconocido", "fuera_de_la_exportacion"})
# Artefactos congelados que viajan en la imagen del motor (apps/tenis/artefactos/); `TENIS_ARTEFACTOS_DIR` lo sobrescribe.
DIRECTORIO_ARTEFACTOS = Path(__file__).resolve().parents[2] / "artefactos"


def cargar_artefacto_activo(db: Any, ruta_directorio: Path | None = None) -> dict[str, Any]:
    """Carga los parámetros del artefacto activo validando la huella SHA-256."""
    row = db.execute(
        "SELECT a.sha256, a.tipo, a.version_modelo, aa.imagen "
        "FROM artefacto_activo aa JOIN artefacto a ON aa.sha256 = a.sha256 "
        "ORDER BY aa.activo_id DESC LIMIT 1"
    ).fetchone()

    if not row:
        raise RuntimeError("No hay artefacto activo configurado en tenis.artefacto_activo")

    sha256_esperado, tipo, version_modelo, imagen = row

    # Plan §H.2: la huella se recalcula al arrancar; si ningún fichero coincide con la registrada, el motor NO sella.
    # Sin ruta fija ni respaldo: solo ficheros dentro del directorio de artefactos de la imagen (o el pasado por parámetro).
    directorio = ruta_directorio or Path(os.environ.get("TENIS_ARTEFACTOS_DIR") or DIRECTORIO_ARTEFACTOS)
    for r in sorted(directorio.glob("*.json")):
        try:
            datos = json.loads(r.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        copia = dict(datos)
        declarada = copia.pop("sha256_contenido", None)
        if huella(copia) == sha256_esperado and declarada in (None, sha256_esperado):
            return {"version_modelo": version_modelo, "sha256": sha256_esperado, "parametros": datos}

    raise FileNotFoundError(f"Ningún fichero de {directorio} tiene la huella del artefacto activo {sha256_esperado}")


def edades_al_corte(db: Any, jugador_1: int, jugador_2: int, corte: datetime) -> tuple[float | None, float | None]:
    """Edad (años) de cada jugador en la fecha del corte, con la misma regla que la exportación PIT: aserción
    `fecha_nacimiento` visible en el corte, la de mayor prioridad de fuente y, a igualdad, la más reciente.
    (fecha_corte − nacimiento) / 365,25; sin fecha de nacimiento → None."""
    out = []
    for j in (jugador_1, jugador_2):
        row = db.execute(
            "SELECT a.valor FROM jugador_asercion a JOIN fuente f ON f.fuente = a.fuente "
            "WHERE a.jugador_id = %s AND a.campo = 'fecha_nacimiento' AND a.recibido_en <= %s "
            "ORDER BY f.prioridad_calendario ASC, a.recibido_en DESC, a.asercion_id DESC LIMIT 1",
            (j, corte),
        ).fetchone()
        try:
            nac = datetime.strptime(row[0], "%Y-%m-%d").replace(tzinfo=UTC) if row else None
        except (TypeError, ValueError):
            nac = None
        out.append(None if nac is None else (corte - nac).days / 365.25)
    return out[0], out[1]


def aplicar_capa_edad(pi_lado1: float, edad_1: float | None, edad_2: float | None, circ_params: dict[str, Any]) -> tuple[float, dict]:
    """Aplica la capa de edad del artefacto (si la trae) a π del lado 1. Devuelve (π', trazas para las entradas selladas).

    Sin `capa_edad` en el artefacto, π pasa intacta. Edad desconocida: solo actúa la pendiente de la capa."""
    cfg = circ_params.get("capa_edad")
    if not cfg:
        return pi_lado1, {}                       # sin capa: las entradas selladas quedan como antes
    capa = capa_edad.CapaEdad.desde_dict(cfg)
    dif = capa_edad.diferencia_edad(float("nan") if edad_1 is None else edad_1, float("nan") if edad_2 is None else edad_2)
    pi = float(capa_edad.aplicar(pi_lado1, dif, capa))
    return pi, {"capa_edad": True, "pi_base": round(pi_lado1, 6),
                "edad_dif": None if math.isnan(float(dif)) else round(float(dif), 3)}


def buscar_partidos_pendientes(
    db: Any, version_modelo: str, fecha_corte_max: datetime | None = None
) -> list[dict[str, Any]]:
    """Encuentra partidos programados que aún no tienen pronóstico sellado para esta versión."""
    ahora_utc = fecha_corte_max or datetime.now(UTC)

    # Solo partidos con hora programada fija/estimada
    # Horario EFECTIVO del partido (`inicio_efectivo`, 0008): el mismo con el que el sellado decide si todavía se puede sellar. Un
    # aplazamiento recibido cuando el partido ya podía haber empezado no cuenta (el partido no es sellable y no se vuelve a intentar),
    # y solo entran partidos que no empezaron o empezaron hace menos de 45 min (el sello tardío evitable se avisa una vez).
    sql = """
    SELECT p.partido_id, p.edicion_id, p.jugador_1, p.jugador_2, p.mejor_de,
           t.circuito, e.superficie, pr.inicio AS inicio_programado_utc,
           (SELECT min(y.recibido_en) FROM programa y WHERE y.partido_id = p.partido_id) AS programa_visto_desde
    FROM partido p
    JOIN edicion e ON p.edicion_id = e.edicion_id
    JOIN torneo t ON e.torneo_id = t.torneo_id
    JOIN LATERAL (SELECT inicio_efectivo(p.partido_id) AS inicio) pr ON pr.inicio IS NOT NULL
    WHERE pr.inicio > %s - interval '45 minutes'
      AND NOT EXISTS (
          SELECT 1 FROM pronostico pro
          WHERE pro.partido_id = p.partido_id
            AND pro.version_modelo = %s
      )
    ORDER BY pr.inicio ASC
    """
    rows = db.execute(sql, (ahora_utc, version_modelo)).fetchall()
    cols = ["partido_id", "edicion_id", "jugador_1", "jugador_2", "mejor_de",
            "circuito", "superficie", "inicio_programado_utc", "programa_visto_desde"]
    return [dict(zip(cols, r)) for r in rows]


def aplicar_capa_mercado(pi: float, precio: dict | None, circ_params: dict[str, Any]) -> tuple[float, dict[str, Any]]:
    """(π final, trazas). Sin capa en el artefacto no cambia nada; sin precio utilizable se queda con π propio y dice por qué."""
    if not circ_params.get("capa_mercado"):
        return pi, {}
    capa = capa_mercado.CapaMercado.desde_dict(circ_params["capa_mercado"])
    if precio is None:
        return pi, {"mercado_usado": False, "mercado_motivo": "sin_precio"}
    if precio["casas"] < capa.min_casas:
        return pi, {"mercado_usado": False, "mercado_motivo": "pocas_casas"}
    final = capa_mercado.aplicar(precio["p"], capa)
    return final, {"mercado_usado": True, "pi_final": round(final, 6)}


def simular_y_sellar_partido(
    db: Any,
    partido: dict[str, Any],
    version_modelo: str,
    version_datos: str,
    parametros: dict[str, Any],
    forzar_corte: datetime | None = None,
    dry_run: bool = False,
    inferencia: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Ejecuta inferencia con parámetros congelados y sella el pronóstico.

    `inferencia` (resultado de `tenis.inferencia.resolver` para este partido) la calcula la pasada del motor una sola vez para
    todos los partidos en ventana; si no se pasa, se calcula aquí solo para este partido."""
    partido_id = partido["partido_id"]
    t_ref = partido["inicio_programado_utc"]
    if not t_ref.tzinfo:
        t_ref = t_ref.replace(tzinfo=UTC)

    ahora_utc = datetime.now(UTC)
    if ahora_utc >= t_ref and forzar_corte is None:
        # Solo es un fallo (y se avisa) si el horario se conocía con tiempo para sellar: con el horario recibido menos de 60 min
        # antes del corte el partido nunca pudo sellarse, y avisar de eso a cada partido sería ruido.
        visto = partido.get("programa_visto_desde")
        evitable = visto is None or (visto.replace(tzinfo=visto.tzinfo or UTC) <= t_ref - timedelta(minutes=60))
        if evitable:
            enviar_alerta("sello_tardio", f"Partido {partido_id} ya inició a las {t_ref.isoformat()}", partido_id=partido_id)
        else:
            log.info("Partido %s omitido: su horario llegó menos de 60 min antes del corte (no evitable)", partido_id)
        return {"estado": "omitido_tardio", "partido_id": partido_id, "evitable": evitable}

    # Corte fijo: T_ref - 60 min
    corte = forzar_corte or (t_ref - timedelta(minutes=60))
    if corte > ahora_utc and forzar_corte is None:
        # Aún no es momento de sellar
        return {"estado": "pendiente_ventana", "partido_id": partido_id, "corte": corte.isoformat()}

    circ = partido["circuito"].lower()
    circ_params = parametros.get("circuitos", {}).get(circ, {})

    # Inferencia REAL: filtro con Ψ congelado reproducido desde la evidencia (tenis.inferencia). Sin valores por omisión.
    if inferencia is None:
        inferencia = inferir(db, parametros, [partido]).get(partido_id, {"ok": False, "motivo": "sin_inferencia"})
    if not inferencia.get("ok"):
        motivo = inferencia.get("motivo", "desconocido")
        if motivo in MOTIVOS_ESPERADOS:
            log.info("Partido %s sin pronóstico (esperado): %s", partido_id, motivo)
        else:
            enviar_alerta("jugador_sin_historia" if motivo == "sin_historia_ni_ranking" else "sin_pronostico",
                          f"Partido {partido_id} sin pronóstico: {motivo}", partido_id=partido_id)
        return {"estado": "omitido_sin_modelo", "partido_id": partido_id, "motivo": motivo}

    psi_r = circ_params["psi_r"]
    sig_eps, rho_eps, c_inf = float(psi_r["sigma_eps"]), float(psi_r["rho_eps"]), float(psi_r.get("c_inf", 0.0))
    mejor_de, decisivo = FORMATOS[inferencia["fmt"]]
    fmt_idx = inferencia["fmt"]
    s_hat, pi_lado1, var_rho = inferencia["s_hat"], inferencia["pi_lado1"], inferencia["var_rho"]
    # Capa de edad (17-nov-2026): solo si el artefacto activo la incluye. Las edades se leen al corte, en vivo.
    e1, e2 = edades_al_corte(db, partido["jugador_1"], partido["jugador_2"], corte) if circ_params.get("capa_edad") else (None, None)
    pi_lado1, traza_edad = aplicar_capa_edad(pi_lado1, e1, e2, circ_params)
    var_pred = var_rho + c_inf

    precio = capa_mercado.precio_al_corte(db, partido_id, corte)
    pi_final, traza_mercado = aplicar_capa_mercado(pi_lado1, precio, circ_params)
    try:
        u = unir(s_hat, pi_final, fmt_idx, sig_eps, rho_eps, var_pred)
    except ValueError:
        if not traza_mercado.get("mercado_usado"):
            raise
        # Precio tan extremo que el simulador no lo alcanza con esta Ŝ: se sella con π propio y queda anotado.
        pi_final, traza_mercado = pi_lado1, traza_mercado | {"mercado_usado": False, "mercado_motivo": "fuera_de_rango"}
        u = unir(s_hat, pi_final, fmt_idx, sig_eps, rho_eps, var_pred)
    inc = sigma_m(sig_eps, rho_eps, var_pred)
    fmt = Formato(mejor_de, decisivo)
    dist = distribucion_mezclada(u.p_a, u.p_b, fmt, inc)
    traza_juegos = {}
    if circ_params.get("capa_juegos") and capa_juegos.aplicable(fmt):
        capa_j = capa_juegos.CapaJuegos.desde_dict(circ_params["capa_juegos"])
        dist, traza_juegos = capa_juegos.inclinar(dist, capa_j), {"capa_juegos": True}

    # Conversión al contrato Pydantic
    contrato_dist = a_contrato(
        dist,
        sets_mas_de=(2.5,) if mejor_de == 3 else (3.5, 4.5),
        juegos_mas_de=(20.5, 21.5, 22.5),
        handicap_sets=(-1.5, 1.5),
    )
    dist_redondeada = redondear_distribucion(contrato_dist)

    entradas = {
        "circuito": circ,
        "superficie": partido["superficie"],
        "S_hat": round(s_hat, 4),
        "pi_modelo": round(pi_lado1, 6),
        "var_pred": round(var_pred, 6),
        "formato": f"mejor_de_{mejor_de}_{decisivo}",
        "prior_ranking": inferencia["prior_ranking"],
        "historia_corta": inferencia["historia_corta"],
        "fatiga_desconocida": inferencia["fatiga_desconocida"],
        "fuente_pi": "mercado_propline" if traza_mercado.get("mercado_usado") else "filtro_psi_congelado",
    } | traza_edad | traza_mercado | traza_juegos

    referencia = {} if precio is None else {"ganador": {
        "prob_lado1": round(precio["p"], 6), "casas": precio["casas"], "evento": precio["evento"],
        "recibido_en": precio["recibido_en"].astimezone(UTC).isoformat()}}

    if dry_run:
        return {
            "estado": "dry_run_ok",
            "partido_id": partido_id,
            "corte": corte.isoformat(),
            "distribucion": dist_redondeada.model_dump(),
            "entradas": entradas,
            "referencia_mercado": referencia,
        }

    try:
        h = sellar_pronostico(
            db=db,
            partido_id=partido_id,
            version_modelo=version_modelo,
            version_datos=version_datos,
            corte=corte,
            entradas=entradas,
            distribucion=dist_redondeada,
            referencia_mercado=referencia,
        )
    except ErrorSellado as exc:
        # Un partido que no se puede sellar (empezó durante la inferencia, horario no fijo...) no tumba la pasada: se registra y se sigue.
        tipo = "sello_tardio" if isinstance(exc, SelloTardioError) else "sin_pronostico"
        enviar_alerta(tipo, f"Partido {partido_id}: {exc}", partido_id=partido_id)
        return {"estado": "error_sellado", "partido_id": partido_id, "motivo": type(exc).__name__}

    return {"estado": "sellado", "partido_id": partido_id, "hash": h}


def _en_ventana(partido: dict[str, Any], ahora: datetime, forzar_corte: datetime | None) -> bool:
    """¿Toca sellar este partido ahora? Mismas reglas que `simular_y_sellar_partido` antes de inferir."""
    t_ref = partido["inicio_programado_utc"]
    if not t_ref.tzinfo:
        t_ref = t_ref.replace(tzinfo=UTC)
    if forzar_corte is not None:
        return True
    return (t_ref - timedelta(minutes=60)) <= ahora < t_ref


def ejecutar_pasada_motor(
    db: Any,
    version_datos: str = "d_actual",
    forzar_corte: datetime | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Ejecuta una pasada completa del motor programado sobre partidos pendientes."""
    try:
        artefacto = cargar_artefacto_activo(db)
    except (FileNotFoundError, RuntimeError) as exc:      # sin artefacto verificable no se sella nada (plan §H.2)
        enviar_alerta("contrato_roto", f"Motor sin artefacto activo verificable: {exc}")
        return {"version_modelo": None, "total_encontrados": 0, "resultados": [], "error": str(exc)}
    v_modelo = artefacto["version_modelo"]
    params = artefacto["parametros"]

    pendientes = buscar_partidos_pendientes(db, v_modelo)

    # El filtro solo se reproduce si algún partido está dentro de su ventana de sellado (una lectura de la base por pasada).
    ahora = datetime.now(UTC)
    en_ventana = [p for p in pendientes if _en_ventana(p, ahora, forzar_corte)]
    try:
        inferencias = inferir(db, params, en_ventana)
    except Exception as exc:                      # sin inferencia no se sella nada: alerta y se reintenta en la pasada siguiente
        log.exception("inferencia fallida")
        enviar_alerta("inferencia_fallida", f"La inferencia del motor falló: {exc!r}")
        inferencias = {p["partido_id"]: {"ok": False, "motivo": "inferencia_fallida"} for p in en_ventana}

    resultados = []
    for p in pendientes:
        try:
            res = simular_y_sellar_partido(
                db=db,
                partido=p,
                version_modelo=v_modelo,
                version_datos=version_datos,
                parametros=params,
                forzar_corte=forzar_corte,
                dry_run=dry_run,
                inferencia=inferencias.get(p["partido_id"], {"ok": False, "motivo": "fuera_de_ventana"}),
            )
        except Exception as exc:                  # un partido con un fallo inesperado no impide sellar los demás de la pasada
            log.exception("fallo inesperado con el partido %s", p["partido_id"])
            enviar_alerta("motor_fallido", f"Partido {p['partido_id']}: {exc!r}", partido_id=p["partido_id"])
            res = {"estado": "error", "partido_id": p["partido_id"], "motivo": type(exc).__name__}
        resultados.append(res)

    return {
        "version_modelo": v_modelo,
        "total_encontrados": len(pendientes),
        "resultados": resultados,
    }


def main(argv=None) -> int:
    """Una pasada del motor (el cron la lanza cada 30 min). Código de salida 0 si terminó; 1 si no pudo sellar por un fallo."""
    import psycopg
    parser = argparse.ArgumentParser(description="Motor programado de tenis v2")
    parser.add_argument("--dry-run", action="store_true", help="Simula sin persistir sellos")
    parser.add_argument("--dsn", default=os.environ.get("PG_DSN"), help="por omisión, la variable de entorno PG_DSN")
    parser.add_argument("--esquema", default="tenis")
    args = parser.parse_args(argv)
    if not args.dsn:
        print("falta --dsn o PG_DSN", flush=True)
        return 1
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", args.esquema):
        print("nombre de esquema no válido", flush=True)
        return 1
    alertas.cargar_estado()                                    # TENIS_ESTADO_ALERTAS: no repetir avisos de pasadas anteriores
    print(f"Motor de tenis v2 iniciado (dry_run={args.dry_run})", flush=True)
    try:
        with psycopg.connect(args.dsn, autocommit=True) as db:
            db.execute(f"SET search_path TO {args.esquema}, public")
            resumen = ejecutar_pasada_motor(db, dry_run=args.dry_run)
    except Exception as exc:                                   # el motor no sella a medias: alerta y sale con error
        log.exception("pasada del motor fallida")
        enviar_alerta("motor_fallido", f"La pasada del motor falló: {exc!r}")
        return 1
    conteo: dict[str, int] = {}
    for r in resumen["resultados"]:
        conteo[r["estado"]] = conteo.get(r["estado"], 0) + 1
    print(json.dumps({"version_modelo": resumen["version_modelo"], "pendientes": resumen["total_encontrados"],
                      "estados": conteo, "error": resumen.get("error")}, ensure_ascii=False), flush=True)
    return 1 if resumen.get("error") else 0


if __name__ == "__main__":
    raise SystemExit(main())
