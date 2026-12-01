"""Simulador de cartera para probar la estrategia con datos históricos.

Simula las monedas candidatas con un único capital, comisiones (órdenes límite) y
deslizamiento del exchange, rebalanceo periódico, el límite de pérdida mensual y el
freno automático de config.yaml.
La decisión se toma con el cierre diario y se ejecuta a ese precio.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .config import Riesgo
from .estrategia import Parametros, mercado_permite_reanudar, pesos_objetivo

# Comisiones en el nivel inicial de cada exchange (menos de 10.000 $ al mes), nov-2026:
# (orden límite / maker, orden a mercado / taker).
# El bot opera con órdenes límite (maker); si no se llenan a tiempo, el resto va a mercado (taker).
COMISIONES = {
    "bitstamp": (0.0030, 0.0040),   # Bitstamp: 0,30% maker, 0,40% taker
    "kraken": (0.0040, 0.0080),     # Kraken Pro: 0,40% maker, 0,80% taker
}
COMISION, COMISION_MERCADO = COMISIONES["bitstamp"]
DESLIZAMIENTO = 0.0005     # 0,05% de margen por precio peor o restos que acaban a mercado
ORDEN_MINIMA = 10.0     # EUR; ajustes menores no se ejecutan
UMBRAL_AJUSTE = 0.02    # no se reajusta una moneda si la diferencia es < 2% del capital
POLVO = 1.0             # EUR; restos menores no se intentan vender (no compensa la comisión)


def comision_de(exchange: str) -> float:
    """Comisión de una orden límite (maker) en el exchange."""
    return COMISIONES.get(exchange, COMISIONES["kraken"])[0]


@dataclass
class Resultado:
    curva: pd.Series
    operaciones: pd.DataFrame
    capital_inicial: float
    metricas: dict = field(default_factory=dict)


def a_utc(fecha) -> pd.Timestamp:
    t = pd.Timestamp(fecha)
    return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")


def rebalancear(unidades: np.ndarray, efectivo: float, precio: np.ndarray, deseado: np.ndarray,
                coste: float) -> tuple[np.ndarray, float, list[tuple[int, str, float]]]:
    """Ajusta la cartera a los pesos `deseado`. Devuelve unidades, efectivo y operaciones (índice, lado, importe EUR).

    Primero vende (libera euros) y luego compra. Ignora ajustes pequeños para ahorrar comisiones,
    salvo cerrar del todo una moneda.
    """
    unidades = unidades.astype(float).copy()
    capital = efectivo + float(unidades @ precio)
    actual = unidades * precio
    diferencia = deseado * capital - actual
    hechas: list[tuple[int, str, float]] = []
    for j in sorted(range(len(precio)), key=lambda j: diferencia[j]):
        d = diferencia[j]
        cerrar_todo = deseado[j] == 0 and actual[j] >= POLVO
        if not cerrar_todo and (abs(d) < ORDEN_MINIMA or abs(d) < UMBRAL_AJUSTE * capital):
            continue
        if d < 0:
            vender = unidades[j] if cerrar_todo else min(-d / precio[j], unidades[j])
            if (unidades[j] - vender) * precio[j] < ORDEN_MINIMA:
                vender = unidades[j]  # lo que quedaría no se podría vender después: fuera todo
            if vender * precio[j] < ORDEN_MINIMA:
                # El exchange no acepta ventas de menos de 10 €. Para no dejar la posición atrapada,
                # se compra el mínimo y se vende todo junto (cuesta dos comisiones pequeñas).
                if efectivo < ORDEN_MINIMA * (1 + coste):
                    continue
                unidades[j] += ORDEN_MINIMA / precio[j]
                efectivo -= ORDEN_MINIMA * (1 + coste)
                hechas.append((j, "compra", ORDEN_MINIMA))
                vender = unidades[j]
            efectivo += vender * precio[j] * (1 - coste)
            unidades[j] -= vender
            hechas.append((j, "venta", vender * precio[j]))
        else:
            importe = min(d, efectivo / (1 + coste))
            if importe < ORDEN_MINIMA:
                continue
            unidades[j] += importe / precio[j]
            efectivo -= importe * (1 + coste)
            hechas.append((j, "compra", importe))
    return unidades, efectivo, hechas


def ejecutar(cierres: pd.DataFrame, p: Parametros, riesgo: Riesgo, capital_inicial: float = 1000.0,
             desde=None, hasta=None, comision: float = COMISION,
             deslizamiento: float = DESLIZAMIENTO, pesos: pd.DataFrame | None = None) -> Resultado:
    """`cierres`: DataFrame diario (índice fecha UTC, una columna por par).

    Los indicadores se calculan con todo el histórico y solo se opera entre
    `desde` y `hasta`. `pesos` permite reutilizar pesos ya calculados.
    """
    pesos = pesos if pesos is not None else pesos_objetivo(cierres, p)
    freno = riesgo.freno
    reanudar = (mercado_permite_reanudar(cierres, p, freno.reactivar, pesos) if freno.activo
                else pd.Series(True, index=cierres.index))
    fechas = cierres.index
    if desde is not None:
        fechas = fechas[fechas >= a_utc(desde)]
    if hasta is not None:
        fechas = fechas[fechas < a_utc(hasta)]
    pares = list(cierres.columns)
    # Monedas que aún no cotizaban: precio 0 y peso 0 (no se pueden comprar).
    precios = cierres.ffill().loc[fechas].fillna(0.0).to_numpy()
    objetivo = pesos.loc[fechas].to_numpy()
    puede_reanudar = reanudar.reindex(fechas).fillna(False).to_numpy()
    coste = comision + deslizamiento

    efectivo = capital_inicial
    unidades = np.zeros(len(pares))
    curva = np.empty(len(fechas))
    operaciones: list[dict] = []
    mes_actual = None
    capital_inicio_mes = capital_inicial
    bloqueado = False
    maximo = capital_inicial   # máximo del capital desde el inicio o desde la última reactivación
    frenado_desde = None       # fecha en que saltó el freno (None si no está frenado)

    for i, fecha in enumerate(fechas):
        precio = precios[i]
        capital = efectivo + float(unidades @ precio)
        mes = (fecha.year, fecha.month)
        if mes != mes_actual:
            mes_actual, capital_inicio_mes, bloqueado = mes, capital, False

        stop_mensual = (not bloqueado
                        and capital <= capital_inicio_mes * (1 - riesgo.perdida_maxima_mensual))
        if stop_mensual:
            bloqueado = True
        salta, reanuda = False, False
        if freno.activo:
            if frenado_desde is None:
                maximo = max(maximo, capital)
                salta = capital <= maximo * (1 - freno.caida_maxima)
                frenado_desde = fecha if salta else None
            elif (fecha - frenado_desde).days >= freno.pausa_dias and puede_reanudar[i]:
                reanuda, frenado_desde, maximo = True, None, capital
        toca_rebalanceo = i % p.rebalanceo_dias == 0 or stop_mensual or salta or reanuda
        if toca_rebalanceo:
            parado = bloqueado or frenado_desde is not None
            deseado = np.zeros(len(pares)) if parado else objetivo[i]
            unidades, efectivo, hechas = rebalancear(unidades, efectivo, precio, deseado, coste)
            motivo = ("freno" if salta else "fin del freno" if reanuda
                      else "stop mensual" if stop_mensual else "rebalanceo")
            operaciones += [{"fecha": fecha, "par": pares[j], "lado": lado, "precio": precio[j],
                             "importe": importe, "motivo": motivo} for j, lado, importe in hechas]
        curva[i] = efectivo + float(unidades @ precio)

    serie = pd.Series(curva, index=fechas, name="capital")
    ops = pd.DataFrame(operaciones, columns=["fecha", "par", "lado", "precio", "importe", "motivo"])
    res = Resultado(serie, ops, capital_inicial)
    res.metricas = metricas(serie, ops, capital_inicial)
    return res


def metricas(curva: pd.Series, ops: pd.DataFrame, capital_inicial: float) -> dict:
    if len(curva) < 2:
        return {}
    final = float(curva.iloc[-1])
    dias = max((curva.index[-1] - curva.index[0]).days, 1)
    diaria = curva.pct_change().dropna()
    mensual = rentabilidad_mensual(curva, capital_inicial)
    return {
        "capital_final": final,
        "rentabilidad_total": final / capital_inicial - 1,
        "rentabilidad_anual": (final / capital_inicial) ** (365 / dias) - 1,
        "caida_maxima": float((curva / curva.cummax() - 1).min()),
        "sharpe": float(diaria.mean() / diaria.std() * np.sqrt(365)) if diaria.std() > 0 else 0.0,
        "operaciones": int(len(ops)),
        "meses_positivos": float((mensual > 0).mean()) if len(mensual) else 0.0,
        "peor_mes": float(mensual.min()) if len(mensual) else 0.0,
        "mejor_mes": float(mensual.max()) if len(mensual) else 0.0,
    }


def rentabilidad_mensual(curva: pd.Series, capital_inicial: float) -> pd.Series:
    fin_mes = curva.resample("ME").last()
    return fin_mes / fin_mes.shift().fillna(capital_inicial) - 1


def comprar_y_mantener(cierres: pd.DataFrame, desde=None, hasta=None) -> pd.Series:
    """Curva de repartir el capital a partes iguales al inicio y no tocarlo (referencia).

    Solo entran las monedas que ya cotizaban el primer día."""
    c = cierres
    if desde is not None:
        c = c[c.index >= a_utc(desde)]
    if hasta is not None:
        c = c[c.index < a_utc(hasta)]
    c = c.loc[:, c.iloc[0].notna()].ffill()
    return (c / c.iloc[0]).mean(axis=1)
