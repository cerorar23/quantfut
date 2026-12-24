"""Decide si un artefacto de equipo recién entrenado puede sustituir al activo. No instala nada.

    python evaluar_renovacion.py exportacion.json candidato.json activo.json informe.json

BLOQUEA (código 3) lo que solo puede ser un artefacto defectuoso: pierde partidos o equipos, retrocede en fecha, salta más de lo que
una renovación normal mueve los pronósticos, o predice peor que el activo los partidos que este no había visto.
AVISA sin bloquear de lo que renovar no arregla y el activo comparte: partidos que no llegan al entrenamiento, renovaciones que no
aprenden nada y una receta que rinde peor que la temporada anterior. Bloquear ahí solo dejaría caducar el modelo.
"""
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import norm

from entrenar_equipo import P, ajustar_dispersion_ot, preparar, recorrer
from nba.v2 import estado_equipo, nucleo

# Renovaciones semanales simuladas de 2023-24 a 2025-26: el margen medio entre parejas de equipos se movió 1,79 como mucho y el total 4,96.
SALTO_MARGEN, SALTO_TOTAL, PARTIDOS_POR_SEMANA = 3.0, 8.0, 50
MIN_NUEVOS, MIN_TEMPORADA = 20, 100
DIAS_COBERTURA, COBERTURA_MINIMA = 14, .9


def logloss(margen, sigma, gana):
    p = np.clip(norm.cdf(np.asarray(margen, float) / sigma), 1e-6, 1 - 1e-6)
    y = np.asarray(gana, float)
    return -(y * np.log(p) + (1 - y) * np.log1p(-p))


def resumen(v):
    v = np.asarray(v, float)
    return dict(media=float(v.mean()), error=float(v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else None)


def esperado(a, local, visit, ajuste=0.):
    r = nucleo.Ratings(dict(a['ataque']), dict(a['defensa']), a['liga'], a['localia'], a['partidos'])
    pl, pv = r.esperado(local, visit, ajuste)
    ritmo = (a['ritmo'][local] + a['ritmo'][visit]) / 200
    return pl * ritmo, pv * ritmo


def salto(candidato, activo):
    """Cambio absoluto medio del margen y del total previstos sobre todas las parejas de equipos comunes."""
    t = sorted(set(candidato['ritmo']) & set(activo['ritmo']))
    d = np.array([np.subtract(esperado(candidato, a, b), esperado(activo, a, b)) for a in t for b in t if a != b])
    return float(np.abs(d[:, 0] - d[:, 1]).mean()), float(np.abs(d.sum(axis=1)).mean())


def descansos(juegos):
    """Ajuste de descanso previo de cada partido, igual que en `recorrer`."""
    ultimo, ajuste, dia = {}, {}, None
    pendientes = []
    for g in juegos:
        if g['fecha'] != dia:
            for t, f in pendientes:
                ultimo[t] = f
            pendientes, dia = [], g['fecha']
        f = date.fromisoformat(g['fecha'])
        dias = [(f - ultimo[t]).days if t in ultimo else 7 for t in (g['local'], g['visit'])]
        ajuste[g['pid']] = nucleo.ajuste_descanso(*dias, P)
        pendientes += [(g['local'], f), (g['visit'], f)]
    return ajuste


def comparar_nuevos(juegos, registros, candidato, activo):
    """Partidos posteriores al activo: el activo congelado contra la receta renovada, que predice cada día antes de aprenderlo."""
    ajuste = descansos(juegos)
    s = [g for g in registros if g['fecha'] > activo['datos_hasta'] and {g['local'], g['visit']} <= set(activo['ritmo'])]
    if not s:
        return dict(n=0)
    y = [g['pl'] > g['pv'] for g in s]
    prev = np.array([esperado(activo, g['local'], g['visit'], ajuste[g['pid']]) for g in s])
    act = logloss(prev[:, 0] - prev[:, 1], activo['sigma_margen'], y)
    can = logloss([g['mu_l'] - g['mu_v'] for g in s], candidato['sigma_margen'], y)
    return dict(n=len(s), candidato=float(can.mean()), activo=float(act.mean()), diferencia=resumen(can - act))


def rendimiento(registros, temporada):
    """Receta fuera de muestra en una temporada; dispersión y frecuencia local salen solo de temporadas anteriores."""
    antes = [g for g in registros if g['temporada'] < temporada]
    s = [g for g in registros if g['temporada'] == temporada]
    if not s or len(antes) < 200:
        return dict(temporada=temporada, n=len(s))
    y = np.array([g['pl'] > g['pv'] for g in s], float)
    margen = np.array([g['mu_l'] - g['mu_v'] for g in s])
    base = np.mean([g['pl'] > g['pv'] for g in antes])
    ll = logloss(margen, ajustar_dispersion_ot(antes)['sigma_margen'], y)
    lb = -(y * np.log(base) + (1 - y) * np.log1p(-base))
    total = np.array([g['pl'] + g['pv'] - g['mu_l'] - g['mu_v'] for g in s])
    real = np.array([g['pl'] - g['pv'] for g in s])
    return dict(temporada=temporada, n=len(s), hasta=s[-1]['fecha'], logloss=resumen(ll), logloss_base=float(lb.mean()),
                ventaja_sobre_base=resumen(lb - ll), sesgo_total=resumen(total), rmse_margen=float(np.sqrt(np.mean((real - margen) ** 2))))


def cobertura(filas, juegos):
    """Partidos terminados de las últimas dos semanas con datos que el entrenamiento sí pudo usar."""
    hasta = max(date.fromisoformat(f[1]) for f in filas)
    desde = (hasta - timedelta(days=DIAS_COBERTURA - 1)).isoformat()
    jugados = {(f[1], f[3], f[4]) for f in filas if f[1] >= desde}
    usados = jugados & {(g['fecha'], g['local'], g['visit']) for g in juegos}
    return dict(desde=desde, hasta=hasta.isoformat(), jugados=len(jugados), usados=len(usados))


def evaluar(obj, candidato, activo):
    juegos, descartes = preparar(obj)
    *_, registros = recorrer(juegos)
    bloqueos, avisos = [], []
    nuevos = candidato['partidos'] - activo['partidos']
    if nuevos < 0:
        bloqueos.append(f"aprendió {-nuevos} partidos menos que el activo")
    if candidato['datos_hasta'] < activo['datos_hasta']:
        bloqueos.append(f"sus datos acaban el {candidato['datos_hasta']}, antes que los del activo ({activo['datos_hasta']})")
    faltan = sorted(set(activo['ritmo']) - set(candidato['ritmo']))
    if faltan:
        bloqueos.append('faltan equipos: ' + ', '.join(faltan))
    margen, total = salto(candidato, activo)
    holgura = max(1., float(np.sqrt(max(nuevos, 0) / PARTIDOS_POR_SEMANA)))
    if margen > SALTO_MARGEN * holgura or total > SALTO_TOTAL * holgura:
        bloqueos.append(f"los pronósticos saltan demasiado ({margen:.1f} puntos de margen y {total:.1f} de total de media)")
    comparacion = comparar_nuevos(juegos, registros, candidato, activo)
    if comparacion['n'] >= MIN_NUEVOS:
        d = comparacion['diferencia']
        if d['media'] > 2 * d['error']:
            bloqueos.append(f"predice peor que el activo los {comparacion['n']} partidos nuevos (+{d['media']:.3f} de log-loss)")

    c = cobertura(obj['rows'], juegos)
    if c['usados'] < COBERTURA_MINIMA * c['jugados']:
        avisos.append(f"el entrenamiento solo pudo usar {c['usados']} de {c['jugados']} partidos entre el {c['desde']} y el "
                      f"{c['hasta']} (sin estadísticas de equipo)")
    if nuevos == 0 and c['hasta'] > activo['datos_hasta']:
        avisos.append(f"la renovación no aprendió ningún partido: sus datos siguen en el {candidato['datos_hasta']}")
    temporadas = sorted({g['temporada'] for g in registros})
    actual = rendimiento(registros, temporadas[-1])
    previa = rendimiento(registros, temporadas[-2]) if len(temporadas) > 1 else None
    if actual['n'] >= MIN_TEMPORADA and 'logloss' in actual:
        if actual['ventaja_sobre_base']['media'] <= 0:
            avisos.append(f"en {actual['temporada']} no mejora a predecir siempre la frecuencia local")
        if previa and 'logloss' in previa:
            dif = actual['logloss']['media'] - previa['logloss']['media']
            if dif > 2 * np.hypot(actual['logloss']['error'], previa['logloss']['error']):
                avisos.append(f"rinde peor que la temporada anterior (log-loss {actual['logloss']['media']:.3f} frente a "
                              f"{previa['logloss']['media']:.3f}); renovar no lo arregla")
    return dict(instalar=not bloqueos, bloqueos=bloqueos, avisos=avisos, partidos_nuevos=nuevos, salto_margen=margen, salto_total=total,
                comparacion_partidos_nuevos=comparacion, cobertura=c, temporada_actual=actual, temporada_anterior=previa, descartes=descartes)


def mensaje(r):
    """Texto para Telegram, o cadena vacía si no hay nada que contar."""
    partes = []
    if r['bloqueos']:
        partes.append('NBA: el modelo de equipo renovado NO se instala y sigue el anterior. Motivo: ' + '; '.join(r['bloqueos']) + '.')
    if r['avisos']:
        partes.append('NBA, modelo de equipo: ' + '; '.join(r['avisos']) + '.')
    return '\n'.join(partes)


def main(origen, ruta_candidato, ruta_activo, destino):
    if destino.exists():
        raise ValueError('no se sobrescribe evidencia')
    artefactos = []
    for ruta in (ruta_candidato, ruta_activo):
        huella = hashlib.sha256(ruta.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        artefactos.append(dict(estado_equipo.cargar(str(ruta), huella), huella=huella))
    r = evaluar(json.loads(origen.read_text(encoding='utf-8-sig')), *artefactos)
    r = dict(candidato=artefactos[0]['huella'][:12], activo=artefactos[1]['huella'][:12], capturado_en_utc=artefactos[0]['capturado_en_utc'],
             **r, mensaje=mensaje(r))
    destino.write_text(json.dumps(r, ensure_ascii=False), encoding='utf8')
    print(json.dumps(r, ensure_ascii=False))
    return 0 if r['instalar'] else 3


if __name__ == '__main__':
    raise SystemExit(main(*map(Path, sys.argv[1:5])))
