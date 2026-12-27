"""Explicit Firebase identity and authenticated installation preferences."""
from __future__ import annotations

import logging
import os
import re
from typing import Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator

from . import cuentas as api, ratelimit
from ..comercial import cuentas, firebase
from ..comercial.firebase_notificaciones import POR_DEFECTO as DEFAULT_KINDS, SILENCIO, TIPOS
from ..comercial.cuentas import CuentaError
from ..db import conn, query, query_one

_log = logging.getLogger(__name__)
_bearer = HTTPBearer(auto_error=False)
router = APIRouter(prefix='/app/v1/firebase', tags=['firebase'],
                   dependencies=[Depends(api.require_enabled)])
Language = Literal['es', 'en', 'pt', 'fr', 'it', 'de']
Sport = Literal['futbol', 'nba', 'tenis']
ALL_SPORTS = ['futbol', 'nba', 'tenis']
# Tipos de aviso que la cuenta puede elegir (PLAN_NOTIFICACIONES_PUSH_20261119 §4). `general` y `cuenta`
# no se eligen: siempre llegan si las notificaciones están activas.
PushKind = Literal['pick_gratis', 'escalera', 'parley', 'vip_listos', 'resumen_resultados',
                   'inicio_partido', 'recordatorio_monedas']
_ZONE = re.compile(r'^[A-Za-z_]+(/[A-Za-z0-9_+-]+){0,2}$')


def fail(error: CuentaError):
    _log.warning('identidad Firebase rechazada: %s', error.code)
    status = 401 if error.code == 'firebase_token_invalido' else (
        503 if error.code in ('firebase_no_configurado', 'firebase_no_disponible', 'firebase_deshabilitado') else 409)
    raise HTTPException(status, {'code': error.code, 'message': error.message})


def check_app_token(request: Request) -> None:
    token = request.headers.get('x-firebase-appcheck')
    enforce = os.getenv('FIREBASE_APPCHECK_ENFORCE', '0') == '1'
    if not token:
        if enforce:
            raise HTTPException(403, {'code': 'app_check_requerido', 'message': 'Actualiza la app para continuar'})
        return
    from firebase_admin import app_check
    try:
        app_check.verify_token(token, app=firebase.admin_app())
    except Exception:
        if enforce:
            raise HTTPException(403, {'code': 'app_check_invalido', 'message': 'No se pudo comprobar esta instalación'}) from None


def firebase_account(creds: HTTPAuthorizationCredentials | None, request: Request) -> dict:
    if not creds:
        raise HTTPException(401, {'code': 'no_autenticado', 'message': 'Inicia sesión'})
    check_app_token(request)
    try:
        claims = firebase.verify_identity(creds.credentials)
        account = firebase.identity_account(claims)
    except CuentaError as error:
        fail(error)
    if not account:
        _log.warning('identidad Firebase sin cuenta activa vinculada')
        raise HTTPException(401, {'code': 'firebase_sin_cuenta', 'message': 'Vuelve a iniciar sesión'})
    return {**account, '_identity': 'firebase', '_token': creds.credentials}


class ConnectIn(BaseModel):
    id_token: str = Field(min_length=1, max_length=8192)
    terms_version: str | None = Field(default=None, max_length=40)
    privacy_version: str | None = Field(default=None, max_length=40)
    language: Language = 'es'


@router.post('/connect', response_model=api.MeOut)
def connect(body: ConnectIn, request: Request,
            creds: HTTPAuthorizationCredentials | None = Depends(_bearer)):
    api._limit(request, 'firebase_connect', 15, 300)
    check_app_token(request)
    existing = None
    if creds:
        if request.headers.get('x-qf-identity') == 'firebase':
            raise HTTPException(400, 'La vinculación requiere la sesión de la cuenta existente')
        existing = cuentas.account_from_access(api.redis_client(), creds.credentials)
        if not existing:
            raise HTTPException(401, {'code': 'no_autenticado', 'message': 'Accede de nuevo a tu cuenta existente'})
    try:
        claims = firebase.verify_identity(body.id_token)
        account = firebase.connect_identity(claims, body.terms_version, body.privacy_version,
                                            body.language, existing)
    except CuentaError as error:
        fail(error)
    return api.me(account)


_WEB_CONFIG_ENV = {'apiKey': 'FIREBASE_WEB_API_KEY', 'appId': 'FIREBASE_WEB_APP_ID',
                   'authDomain': 'FIREBASE_WEB_AUTH_DOMAIN', 'projectId': 'FIREBASE_PROJECT_ID'}


@router.get('/web-config')
def web_config():
    """Configuración pública del SDK web de Firebase (la apiKey web no es un secreto)."""
    config = {key: os.getenv(env, '') for key, env in _WEB_CONFIG_ENV.items()}
    if os.getenv('FIREBASE_AUTH_ENABLED', '0') != '1' or not all(config.values()):
        raise HTTPException(503, {'code': 'firebase_no_configurado',
                                  'message': 'El acceso con Google todavía no está disponible'})
    return {**config, 'consentVersion': firebase.CONSENT_VERSION}


class WebSessionIn(BaseModel):
    id_token: str = Field(min_length=1, max_length=8192)
    accepted_terms: bool = False
    language: Language = 'es'


@router.post('/web-session', response_model=api.TokensOut)
def web_session(body: WebSessionIn, request: Request, response: Response):
    """Cambia un ID token de Google por la misma sesión de cookie que el acceso con correo."""
    api._limit(request, 'firebase_web', 15, 300)
    version = firebase.CONSENT_VERSION if body.accepted_terms else None
    try:
        claims = firebase.verify_identity(body.id_token)
        account = firebase.connect_identity(claims, version, version, body.language,
                                            web_context=api.web_context(request))
    except CuentaError as error:
        fail(error)
    tokens = cuentas.open_session(api.redis_client(), account['account_id'],
                                  request.headers.get('user-agent'), ratelimit.client_ip(request))
    return api._deliver(tokens, request, response)


class PreferencesIn(BaseModel):
    language: Language = 'es'
    analytics: bool = False
    diagnostics: bool = False
    push_enabled: bool = False
    # None = no tocar lo guardado (apps antiguas no lo envian). NULL en BD = activo.
    ads_measurement: bool | None = None
    # Deportes con aviso push. None = no tocar lo guardado (apps antiguas no lo envian). NULL en BD = todos.
    push_sports: list[Sport] | None = Field(default=None, max_length=3)
    # Tipos de aviso. None = no tocar lo guardado (apps anteriores a P1). NULL en BD = DEFAULT_KINDS.
    # Incluir `recordatorio_monedas` registra el consentimiento explícito (Apple 4.5.4); quitarlo lo retira.
    push_kinds: list[PushKind] | None = Field(default=None, max_length=7)
    # Horas de silencio locales (0-23; iguales = sin silencio). None = no tocar (por defecto 22 y 8).
    quiet_start: int | None = Field(default=None, ge=0, le=23)
    quiet_end: int | None = Field(default=None, ge=0, le=23)


@router.get('/preferences')
def preferences(account: dict = Depends(api.current_account)):
    row = query_one('''SELECT language, analytics, diagnostics, push_enabled,
                              coalesce(ads_measurement, true) AS ads_measurement,
                              coalesce(push_sports, %s::text[]) AS push_sports,
                              coalesce(push_kinds, %s::text[]) AS push_kinds,
                              push_promo_consent_at IS NOT NULL AS push_promo_consent,
                              quiet_start, quiet_end
                       FROM firebase_preferences WHERE account_id=%s''',
                    (ALL_SPORTS, DEFAULT_KINDS, account['account_id']))
    return row or {**PreferencesIn().model_dump(), 'ads_measurement': True, 'push_sports': ALL_SPORTS,
                   'push_kinds': DEFAULT_KINDS, 'push_promo_consent': False, 
                   'quiet_start': SILENCIO[0], 'quiet_end': SILENCIO[1]}


@router.post('/preferences')
def save_preferences(body: PreferencesIn, account: dict = Depends(api.current_account)):
    sports = sorted(set(body.push_sports)) if body.push_sports is not None else None
    kinds = sorted(set(body.push_kinds)) if body.push_kinds is not None else None
    with conn() as c:
        c.execute('''INSERT INTO firebase_preferences (account_id, language, analytics, diagnostics,
                                                       push_enabled, ads_measurement, push_sports, push_kinds,
                                                       push_promo_consent_at, quiet_start, quiet_end)
                     VALUES (%(account)s,%(language)s,%(analytics)s,%(diagnostics)s,%(push)s,%(ads)s,%(sports)s,
                             %(kinds)s,CASE WHEN %(promo)s THEN now() END,
                             coalesce(%(quiet_start)s,22),coalesce(%(quiet_end)s,8))
                     ON CONFLICT (account_id) DO UPDATE SET
                     language=EXCLUDED.language, analytics=EXCLUDED.analytics, diagnostics=EXCLUDED.diagnostics,
                     push_enabled=EXCLUDED.push_enabled,
                     ads_measurement=coalesce(EXCLUDED.ads_measurement, firebase_preferences.ads_measurement),
                     push_sports=CASE WHEN %(set_sports)s THEN EXCLUDED.push_sports
                                      ELSE firebase_preferences.push_sports END,
                     push_kinds=CASE WHEN %(set_kinds)s THEN EXCLUDED.push_kinds
                                     ELSE firebase_preferences.push_kinds END,
                     push_promo_consent_at=CASE
                         WHEN NOT %(set_kinds)s THEN firebase_preferences.push_promo_consent_at
                         WHEN %(promo)s THEN coalesce(firebase_preferences.push_promo_consent_at, now())
                         ELSE NULL END,
                     quiet_start=coalesce(%(quiet_start)s, firebase_preferences.quiet_start),
                     quiet_end=coalesce(%(quiet_end)s, firebase_preferences.quiet_end),
                     updated_at=now()''',
                  {'account': account['account_id'], 'language': body.language, 'analytics': body.analytics,
                   'diagnostics': body.diagnostics, 'push': body.push_enabled, 'ads': body.ads_measurement,
                   'sports': sports, 'set_sports': body.push_sports is not None,
                   'kinds': kinds, 'set_kinds': body.push_kinds is not None,
                   'promo': kinds is not None and 'recordatorio_monedas' in kinds,
                   'quiet_start': body.quiet_start, 'quiet_end': body.quiet_end})
        if not body.push_enabled:
            c.execute('UPDATE push_devices SET enabled=false WHERE account_id=%s', (account['account_id'],))
    return body


class DeviceIn(BaseModel):
    installation_id: UUID
    token: str = Field(min_length=20, max_length=4096)
    platform: Literal['android', 'ios']
    language: Language = 'es'
    # Zona IANA del dispositivo (horas de silencio y hora del sello). None = conservar la guardada.
    timezone: str | None = Field(default=None, max_length=200)

    @field_validator('timezone')
    @classmethod
    def _valid_zone(cls, value):
        if value is None:
            return value
        # Una zona rara («GMT+03:00») no debe dejar al dispositivo sin avisos: se usa la de por defecto.
        if not _ZONE.fullmatch(value):
            return None
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            return None
        return value


@router.post('/devices')
def register_device(body: DeviceIn, request: Request, account: dict = Depends(api.current_account)):
    api._limit(request, 'firebase_device', 30, 300)
    with conn() as c:
        prefs = c.execute('SELECT push_enabled FROM firebase_preferences WHERE account_id=%s',
                          (account['account_id'],)).fetchone()
        if not prefs or not prefs['push_enabled']:
            raise HTTPException(409, {'code': 'notificaciones_desactivadas', 'message': 'Activa las notificaciones primero'})
        # A token has only one owner. In-flight outbox rows also check that owner.
        c.execute('DELETE FROM notification_outbox WHERE installation_id IN '
                  '(SELECT installation_id FROM push_devices WHERE token=%s AND installation_id<>%s)',
                  (body.token, body.installation_id))
        c.execute('DELETE FROM push_devices WHERE token=%s AND installation_id<>%s',
                  (body.token, body.installation_id))
        c.execute('''INSERT INTO push_devices (installation_id, account_id, token, platform, language, timezone)
                     VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (installation_id) DO UPDATE SET
                     account_id=EXCLUDED.account_id, token=EXCLUDED.token, platform=EXCLUDED.platform,
                     language=EXCLUDED.language, timezone=coalesce(EXCLUDED.timezone, push_devices.timezone),
                     enabled=true, updated_at=now()''',
                  (body.installation_id, account['account_id'], body.token, body.platform, body.language,
                   body.timezone))
    return {'registered': True}


class InstallationIn(BaseModel):
    installation_id: UUID


@router.post('/devices/unregister', status_code=204)
def unregister_device(body: InstallationIn, account: dict = Depends(api.current_account)):
    with conn() as c:
        c.execute('UPDATE push_devices SET enabled=false WHERE installation_id=%s AND account_id=%s',
                  (body.installation_id, account['account_id']))


@router.get('/notifications')
def notifications(account: dict = Depends(api.current_account),
                  before: int | None = Query(None, ge=1), limit: int = Query(30, ge=1, le=100)):
    rows = query('''SELECT notification_id, title, body, match_id, sport, kind, created_at, expires_at, read_at
                    FROM account_notifications WHERE account_id=%s AND expires_at>now()
                    AND (%s::bigint IS NULL OR notification_id<%s)
                    ORDER BY notification_id DESC LIMIT %s''',
                 (account['account_id'], before, before, limit))
    # Al tocar un aviso de la bandeja se abre lo mismo que al tocar la notificación.
    return {'notifications': [{**r, 'route': 'match' if r['match_id'] else TIPOS[r['kind']].ruta} for r in rows]}


@router.post('/notifications/{notification_id}/read', status_code=204)
def mark_read(notification_id: int, account: dict = Depends(api.current_account)):
    with conn() as c:
        changed = c.execute('UPDATE account_notifications SET read_at=COALESCE(read_at,now()) '
                            'WHERE notification_id=%s AND account_id=%s',
                            (notification_id, account['account_id'])).rowcount
    if not changed:
        raise HTTPException(404, 'Aviso no disponible')
