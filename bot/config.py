"""Carga y valida config.yaml."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

# Monedas estables y fichas que no tiene sentido "invertir" con esta estrategia.
MONEDAS_EXCLUIDAS = {"USDT", "USDC", "EURC", "EURT", "PAX", "PYUSD", "DAI", "GUSD", "TUSD", "RLUSD", "EUR", "USD", "GBP"}
MAXIMO_CANDIDATAS = 15        # tope de monedas candidatas, para que la lista siga siendo de monedas grandes
EXCHANGES = {"bitstamp", "kraken"}
RAIZ = Path(__file__).resolve().parent.parent


REACTIVACIONES = {"tiempo", "amplia", "btc", "curva"}


@dataclass
class Freno:
    """Freno automático: si el capital cae `caida_maxima` desde su máximo, el bot vende todo,
    espera al menos `pausa_dias` y vuelve a operar solo cuando se cumple la condición `reactivar`:
      - tiempo: basta con que pase la pausa.
      - amplia: al menos la mitad de las monedas candidatas están en tendencia alcista
        (2 de 3 con BTC, ETH y LTC; 6 de 12 con la lista actual).
      - btc: BTC está por encima de su media de 100 días.
      - curva: la estrategia, simulada sin dinero durante la pausa, vuelve a ir bien
        (su curva está por encima de su media de 30 días).
    """
    activo: bool = False
    caida_maxima: float = 0.20
    pausa_dias: int = 30
    reactivar: str = "tiempo"


@dataclass
class Riesgo:
    perdida_maxima_mensual: float = 0.06
    freno: Freno = field(default_factory=Freno)


@dataclass
class Real:
    capital_maximo: float = 200.0   # EUR: capital con el que empieza el bot real; luego solo usa sus propios euros


@dataclass
class Config:
    modo: str = "paper"
    exchange: str = "bitstamp"
    fuente_historica: str = "bitstamp"
    pares: list[str] = field(default_factory=lambda: ["BTC/EUR", "ETH/EUR", "LTC/EUR"])
    timeframe: str = "4h"
    capital_inicial: float = 1000.0
    riesgo: Riesgo = field(default_factory=Riesgo)
    real: Real = field(default_factory=Real)

    def validar(self) -> "Config":
        if self.modo not in {"paper", "real"}:
            raise ValueError(f"modo debe ser 'paper' o 'real', no '{self.modo}'")
        if self.exchange not in EXCHANGES:
            raise ValueError(f"exchange debe ser uno de {sorted(EXCHANGES)}, no '{self.exchange}'")
        if not self.pares:
            raise ValueError("pares no puede estar vacío")
        if len(self.pares) > MAXIMO_CANDIDATAS:
            raise ValueError(f"como mucho {MAXIMO_CANDIDATAS} monedas candidatas en pares")
        if len(set(self.pares)) != len(self.pares):
            raise ValueError("hay pares repetidos")
        for par in self.pares:
            base, _, cotiza = par.partition("/")
            if cotiza != "EUR":
                raise ValueError(f"{par}: el bot solo opera pares contra EUR")
            if base in MONEDAS_EXCLUIDAS:
                raise ValueError(f"{par} no está permitido: es una moneda estable o fiat")
        if not 0 < self.riesgo.perdida_maxima_mensual <= 0.5:
            raise ValueError("riesgo.perdida_maxima_mensual debe estar entre 0 y 0.5")
        f = self.riesgo.freno
        if not 0 < f.caida_maxima < 1:
            raise ValueError("riesgo.freno.caida_maxima debe estar entre 0 y 1")
        if f.pausa_dias < 0:
            raise ValueError("riesgo.freno.pausa_dias no puede ser negativo")
        if f.reactivar not in REACTIVACIONES:
            raise ValueError(f"riesgo.freno.reactivar debe ser uno de {sorted(REACTIVACIONES)}")
        if self.capital_inicial <= 0:
            raise ValueError("capital_inicial debe ser positivo")
        if self.real.capital_maximo <= 0:
            raise ValueError("real.capital_maximo debe ser positivo")
        return self


def cargar_config(ruta: str | Path | None = None) -> Config:
    ruta = Path(ruta) if ruta else RAIZ / "config.yaml"
    datos = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    datos_riesgo = dict(datos.pop("riesgo", None) or {})
    freno = Freno(**(datos_riesgo.pop("freno", None) or {}))
    riesgo = Riesgo(**datos_riesgo, freno=freno)
    real = Real(**(datos.pop("real", None) or {}))
    return Config(**datos, riesgo=riesgo, real=real).validar()
