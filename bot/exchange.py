"""Conexión con los exchanges a través de ccxt."""
from __future__ import annotations

import os

import ccxt


def crear_exchange(nombre: str = "bitstamp", con_claves: bool = False) -> ccxt.Exchange:
    """Crea el cliente del exchange.

    Sin claves solo se pueden leer datos públicos (precios, velas), que es todo lo
    que necesita el modo paper. Las claves se leen de variables de entorno
    (BITSTAMP_API_KEY / BITSTAMP_API_SECRET, o KRAKEN_...) y solo se usan para
    comprobar la cuenta y en modo real.
    """
    clase = getattr(ccxt, nombre)
    # Solo mercado al contado (spot): nada de margen, futuros ni apalancamiento.
    opciones: dict = {"enableRateLimit": True, "options": {"defaultType": "spot"}}
    if con_claves:
        prefijo = nombre.upper()
        # strip(): al copiar y pegar la clave suele colarse un salto de línea o un espacio
        clave = (os.environ.get(f"{prefijo}_API_KEY") or "").strip()
        secreto = (os.environ.get(f"{prefijo}_API_SECRET") or "").strip()
        if not clave or not secreto:
            raise RuntimeError(
                f"Faltan {prefijo}_API_KEY y {prefijo}_API_SECRET en las variables de entorno"
            )
        opciones.update(apiKey=clave, secret=secreto)
    return clase(opciones)


def precio_actual(exchange: ccxt.Exchange, par: str) -> float:
    ticker = exchange.fetch_ticker(par)
    return float(ticker["last"])
