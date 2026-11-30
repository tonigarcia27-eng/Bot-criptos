"""Estrategia: rotación por momentum con filtro de tendencia y control de volatilidad.

Una vez a la semana, con velas diarias, sobre la lista de monedas candidatas (`pares`):
  1. Solo se considera una moneda si está en tendencia alcista: su precio está
     por encima de su media de `media` días Y ha subido en los últimos
     `momentum` días.
  2. Selección: de las que están en tendencia, el bot se queda con las
     `max_monedas` que mejor suben *en relación con su riesgo* (subida de los
     últimos `momentum` días dividida por su volatilidad). Así prefiere una
     moneda que sube de forma estable a otra que sube lo mismo dando bandazos.
  3. Cada moneda elegida ocupa como máximo 1/`max_monedas` del capital (1/3 con
     3 monedas). Si hay menos monedas en tendencia, el resto queda en euros.
  4. Control de volatilidad: si una moneda se mueve mucho (volatilidad anual
     por encima de `vol_objetivo`), se compra menos de ella en proporción.

Con solo BTC, ETH y LTC y `max_monedas` = 3 es exactamente la estrategia original.

En mercados bajistas el bot acaba casi todo en euros, que es lo que limita
las pérdidas. En mercados alcistas va invertido y captura la subida.

Se probó primero un cruce de medias en velas de 4h; con 8 años de datos
reales no superó la validación walk-forward y se descartó.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Parametros:
    media: int = 50            # días de la media móvil (filtro de tendencia)
    momentum: int = 30         # días para medir si la moneda está subiendo
    vol_objetivo: float = 0.5  # volatilidad anual objetivo por moneda (0 = sin control)
    vol_ventana: int = 20      # días para medir la volatilidad
    rebalanceo_dias: int = 7   # cada cuántos días se ajusta la cartera
    max_monedas: int = 3       # cuántas monedas como máximo tiene a la vez (las mejores del momento)

    def como_dict(self) -> dict:
        return asdict(self)

    @property
    def dias_minimos(self) -> int:
        return max(self.media, self.momentum, self.vol_ventana) + 1


def a_diario(df: pd.DataFrame) -> pd.Series:
    """Cierre diario (UTC) a partir de velas de cualquier temporalidad."""
    return df.set_index("fecha")["close"].resample("1D").last().dropna()


def cierres_diarios(datos: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Un cierre diario por par. Las monedas que empezaron a cotizar más tarde tienen
    huecos (NaN) al principio: hasta que tienen historia suficiente no se pueden elegir."""
    return pd.DataFrame({par: a_diario(df) for par, df in datos.items()}).dropna(how="all")


def en_tendencia(cierres: pd.DataFrame, p: Parametros) -> pd.DataFrame:
    """True el día en que la moneda está por encima de su media y ha subido en `momentum` días."""
    media = cierres.rolling(p.media).mean()
    subida = cierres / cierres.shift(p.momentum) - 1
    return (cierres > media) & (subida > 0)


def volatilidad(cierres: pd.DataFrame, ventana: int) -> pd.DataFrame:
    """Volatilidad anual de cada moneda con los últimos `ventana` días."""
    return cierres.pct_change(fill_method=None).rolling(ventana).std() * np.sqrt(365)


def puntuacion(cierres: pd.DataFrame, p: Parametros) -> pd.DataFrame:
    """Subida de los últimos `momentum` días dividida por la volatilidad (mayor = mejor).

    Es la "subida ajustada por riesgo": cuánto ha subido por cada unidad de bandazo.
    """
    subida = cierres / cierres.shift(p.momentum) - 1
    vol = volatilidad(cierres, max(p.vol_ventana, 20))
    return subida / vol


def seleccion(cierres: pd.DataFrame, p: Parametros) -> pd.DataFrame:
    """True para las monedas elegidas cada día: en tendencia y entre las `max_monedas` mejores."""
    tendencia = en_tendencia(cierres, p)
    nota = puntuacion(cierres, p).where(tendencia)
    puesto = nota.rank(axis=1, ascending=False, method="first")
    return tendencia & (puesto <= p.max_monedas)


def pesos_objetivo(cierres: pd.DataFrame, p: Parametros) -> pd.DataFrame:
    """Peso objetivo de cada moneda (0 a 1/k) calculado con el cierre de cada día.

    k = `max_monedas` (o el número de monedas candidatas, si hay menos).
    """
    k = max(1, min(p.max_monedas, cierres.shape[1]))
    media = cierres.rolling(p.media).mean()
    subida = cierres / cierres.shift(p.momentum) - 1
    pesos = seleccion(cierres, p).astype(float) / k
    if p.vol_objetivo > 0:
        pesos = pesos * (p.vol_objetivo / volatilidad(cierres, p.vol_ventana)).clip(upper=1.0)
    pesos[media.isna() | subida.isna()] = 0.0
    return pesos.fillna(0.0)


def curva_sin_dinero(cierres: pd.DataFrame, pesos: pd.DataFrame) -> pd.Series:
    """Cómo habría evolucionado la estrategia (sin comisiones, ajustando a diario) con los pesos dados.

    Sirve para saber si la estrategia "vuelve a funcionar" mientras el freno la tiene parada.
    """
    rend = (pesos.shift().fillna(0.0) * cierres.pct_change(fill_method=None).fillna(0.0)).sum(axis=1)
    return (1 + rend).cumprod()


def mercado_permite_reanudar(cierres: pd.DataFrame, p: Parametros, modo: str,
                             pesos: pd.DataFrame | None = None) -> pd.Series:
    """Para cada día, si se cumple la condición de reactivación del freno (ver config.Freno)."""
    if modo == "tiempo":
        return pd.Series(True, index=cierres.index)
    if modo == "amplia":
        # al menos la mitad de las monedas que ya cotizan (2 de 3 con BTC, ETH y LTC)
        disponibles = cierres.notna().sum(axis=1)
        return en_tendencia(cierres, p).sum(axis=1) >= np.maximum(2, np.ceil(disponibles / 2))
    if modo == "btc":
        btc = next(c for c in cierres.columns if c.startswith("BTC"))
        return cierres[btc] > cierres[btc].rolling(100).mean()
    if modo == "curva":
        curva = curva_sin_dinero(cierres, pesos if pesos is not None else pesos_objetivo(cierres, p))
        return curva > curva.rolling(30).mean()
    raise ValueError(f"reactivación desconocida: {modo}")
