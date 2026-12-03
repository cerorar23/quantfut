"""Medición de los sellos contra TML: solo cuentan los liquidables y sin ambigüedad, con las mismas reglas del walk-forward."""
import importlib.util
import json
from pathlib import Path

import numpy as np

ruta = Path(__file__).resolve().parents[1] / "ops" / "medir_sellos.py"
spec = importlib.util.spec_from_file_location("medir_sellos", ruta)
ms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ms)


def sello(ganador, gana_a=0.6, estado="completado", sets=((6, 3), (6, 4)), sc=2, n_resultados=1, edad=None, version="tenis-2.2+abc"):
    res = {"tml_partido": 1, "lunes": "2026-11-16", "ronda": "R16", "estado": estado, "ganador": ganador, "retira": None,
           "sets": [[a, b, None, None] for a, b in sets], "sets_completos": sc}
    return {"pronostico_id": 1, "partido_id": 1, "version_modelo": version, "circuito": "atp", "pi_base": "0.55", "pi_modelo": str(gana_a),
            "edad_dif": edad, "mercados": {"gana_a": gana_a, "sets_mas_de": {"2.5": 0.3}, "primer_set_a": 0.55,
                                           "juegos_mas_de": {"20.5": 0.5, "21.5": 0.45, "22.5": 0.4}},
            "resultados_tml": [res] * n_resultados if n_resultados else None}


def test_solo_cuentan_los_liquidables_y_sin_ambiguedad():
    datos = [sello(1), sello(2), sello(1, n_resultados=0), sello(1, n_resultados=2),            # sin resultado y ambiguo: fuera
             sello(1, estado="retirada", sets=((3, 6),), sc=0),                                 # retirada sin set completo: fuera
             sello(1, estado="retirada", sets=((6, 3), (2, 1)), sc=1),                          # retirada con un set: dentro
             sello(None)]                                                                       # sin ganador: fuera
    filas = ms.liquidables(datos)
    assert len(filas) == 3 and [f["y"] for f in filas] == [1.0, 0.0, 1.0]
    assert filas[0]["juegos"] == 19 and filas[0]["sets3"] == 0.0 and filas[0]["set1"] == 1.0
    assert filas[2]["completado"] is False                                                      # los mercados de juegos no miden retiradas


def test_informe_reproduce_la_logloss_y_dice_cuando_hay_pocos_partidos(tmp_path, capsys):
    datos = [sello(1, 0.7) for _ in range(6)] + [sello(2, 0.7) for _ in range(4)]
    texto = ms.informe(datos)
    esperado = -(0.6 * np.log(0.7) + 0.4 * np.log(0.3))
    assert f"logloss {esperado:.4f}" in texto and "n= 10" in texto and "acierto 0.600" in texto
    assert "muy pocos partidos" in ms.informe([sello(1)])
    f = tmp_path / "s.json"
    f.write_text(json.dumps(datos), encoding="utf-8")
    assert ms.main([str(f)]) == 0 and "GANADOR" in capsys.readouterr().out
    assert ms.main([]) == 2
