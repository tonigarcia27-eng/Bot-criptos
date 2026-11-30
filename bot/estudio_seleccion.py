"""Estudio: ¿mejora el bot si elige él mismo las monedas entre una lista más amplia?

Compara, con los mismos frenos de riesgo de config.yaml y las comisiones del exchange:
  - Actual: solo BTC, ETH y LTC (como hasta ahora).
  - Selección: el bot elige cada semana las `max_monedas` mejores de la lista de
    candidatas (`pares` de config.yaml), por subida ajustada por riesgo.

Para que el resultado sea honesto:
  - Se separa el periodo en dos: hasta dic-2022 (donde se podrían haber elegido los
    ajustes) y desde dic-2022 (prueba limpia, la columna que cuenta).
  - Aviso de "sesgo de supervivencia": las monedas candidatas son las que HOY siguen
    siendo grandes y cotizan en el exchange. En 2018 no se sabía cuáles iban a
    sobrevivir, así que el pasado favorece algo a la selección.
"""
from __future__ import annotations

from dataclasses import replace

import pandas as pd

from .backtest import DESLIZAMIENTO, comision_de, comprar_y_mantener, ejecutar
from .config import Config
from .estrategia import Parametros

CORTE = "2022-12-06"   # mismo corte que el resto de estudios del bot
BASICAS = ["BTC/EUR", "ETH/EUR", "LTC/EUR"]


def variantes(p: Parametros, cierres: pd.DataFrame) -> list[tuple[str, list[str], Parametros]]:
    todas = list(cierres.columns)
    basicas = [c for c in BASICAS if c in todas]
    v = [("Actual: BTC, ETH y LTC", basicas, replace(p, max_monedas=3))]
    for k in (2, 3, 4, 5):
        v.append((f"Selección entre {len(todas)}, máx. {k} monedas", todas, replace(p, max_monedas=k)))
    v.append((f"Selección entre {len(todas)}, máx. 3, más prudente (vol 30%)", todas,
              replace(p, max_monedas=3, vol_objetivo=0.3)))
    for m in (30, 90):
        v.append((f"Selección entre {len(todas)}, máx. 3, momentum {m} días", todas,
                  replace(p, max_monedas=3, momentum=m)))
    return v


def _fila(nombre: str, r, ref: float) -> dict:
    m = r.metricas
    años = max((r.curva.index[-1] - r.curva.index[0]).days / 365, 1e-9)
    return {"opción": nombre, "anual": m["rentabilidad_anual"], "caída": m["caida_maxima"],
            "sharpe": m["sharpe"], "meses+": m["meses_positivos"], "peor mes": m["peor_mes"],
            "ops/año": m["operaciones"] / años, "ref": ref}


def estudiar(cierres: pd.DataFrame, p: Parametros, cfg: Config, capital: float = 200.0) -> dict:
    comision = comision_de(cfg.exchange)
    inicio = cierres.index[0] + pd.Timedelta(days=max(p.dias_minimos, 120))
    tramos = {"Prueba limpia (dic-2022 a hoy)": (CORTE, None),
              "Antes (2018 a nov-2022)": (inicio, CORTE),
              "Todo el histórico": (inicio, None)}
    tablas: dict[str, list[dict]] = {}
    elegidas: dict[str, int] = {}
    for tramo, (desde, hasta) in tramos.items():
        filas = []
        for nombre, pares, q in variantes(p, cierres):
            c = cierres[pares]
            r = ejecutar(c, q, cfg.riesgo, capital, desde=desde, hasta=hasta,
                         comision=comision, deslizamiento=DESLIZAMIENTO)
            ref = comprar_y_mantener(cierres[BASICAS], desde, hasta)
            años = max((ref.index[-1] - ref.index[0]).days / 365, 1e-9)
            filas.append(_fila(nombre, r, float(ref.iloc[-1]) ** (1 / años) - 1))
            if tramo.startswith("Prueba") and nombre.endswith("máx. 3 monedas"):
                for par in r.operaciones.loc[r.operaciones["lado"] == "compra", "par"]:
                    elegidas[par] = elegidas.get(par, 0) + 1
        tablas[tramo] = filas
    desde_cuando = {c: f"{cierres[c].first_valid_index():%Y-%m}" for c in cierres.columns}
    return {"tablas": tablas, "elegidas": elegidas, "desde": desde_cuando, "comision": comision}


def informe(e: dict, cfg: Config, capital: float = 200.0) -> str:
    l = ["# ¿Mejor que el bot elija las monedas? Backtest", "",
         f"Exchange: {cfg.exchange.capitalize()} · comisión orden límite {e['comision']:.2%} + "
         f"{DESLIZAMIENTO:.2%} de margen · capital {capital:,.0f} € · mismos frenos de riesgo "
         f"(pérdida mensual {cfg.riesgo.perdida_maxima_mensual:.0%}, freno "
         f"{cfg.riesgo.freno.caida_maxima:.0%} desde el máximo).", "",
         "Monedas candidatas (desde cuándo hay datos): "
         + ", ".join(f"{c.split('/')[0]} ({d})" for c, d in e["desde"].items()), ""]
    for tramo, filas in e["tablas"].items():
        ref = filas[0]["ref"]
        l += [f"## {tramo}", "", f"Comprar y mantener BTC+ETH+LTC: {ref:+.1%} al año", "",
              "| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |",
              "|---|---|---|---|---|---|---|"]
        l += [f"| {f['opción']} | {f['anual']:+.1%} | {f['caída']:.0%} | {f['sharpe']:.2f} | "
              f"{f['meses+']:.0%} | {f['peor mes']:+.1%} | {f['ops/año']:.0f} |" for f in filas]
        l.append("")
    if e["elegidas"]:
        orden = sorted(e["elegidas"].items(), key=lambda x: -x[1])
        l += ["## Qué monedas compró (prueba limpia, máx. 3)", "",
              ", ".join(f"{par.split('/')[0]} ({n})" for par, n in orden), ""]
    l += ["## Avisos", "",
          "- Sesgo de supervivencia: las candidatas son monedas que hoy siguen siendo grandes. "
          "El pasado favorece algo a la selección; en real, espera algo menos.",
          "- Ningún resultado pasado garantiza resultados futuros.", ""]
    return "\n".join(l)
