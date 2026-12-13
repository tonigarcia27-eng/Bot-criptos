"""Paper trading: el bot opera con dinero simulado y precios reales del exchange (Bitstamp).

Se ejecuta una vez al día (GitHub Actions, poco después de las 00:00 UTC):
  1. Descarga las velas diarias cerradas del exchange.
  2. Calcula los pesos de la estrategia con el último cierre.
  3. Si toca (cada `rebalanceo_dias`, por el límite de pérdida mensual o por el
     freno automático),
     ajusta la cartera simulada al precio actual, con la comisión del exchange.
  4. Guarda el estado, las operaciones y el resumen en la carpeta `paper/`.

La lógica es la misma que la del backtesting (bot/backtest.py), para que lo
que se ve en simulado se parezca a lo que se probó.
"""
from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .backtest import DESLIZAMIENTO, comision_de, rebalancear
from .config import RAIZ, Config
from .estrategia import Parametros, mercado_permite_reanudar, pesos_objetivo

CARPETA = RAIZ / "paper"
# Bitstamp no acepta órdenes de menos de 10 €. Para que cada moneda tenga una posición que se
# pueda comprar y vender, el bot reserva al menos 15 € por moneda: con 60 € tiene como mucho 4.
EUR_POR_MONEDA = 15.0


def monedas_posibles(p: Parametros, capital: float) -> Parametros:
    """Limita `max_monedas` a las que caben con el capital (al menos EUR_POR_MONEDA cada una)."""
    return replace(p, max_monedas=max(1, min(p.max_monedas, int(capital // EUR_POR_MONEDA))))


@dataclass
class Estado:
    inicio: str
    capital_inicial: float
    efectivo: float
    unidades: dict[str, float]
    precios_inicio: dict[str, float]          # para comparar con comprar y mantener
    mes: str = ""
    capital_inicio_mes: float = 0.0
    bloqueado: bool = False
    ultimo_rebalanceo: str = ""
    maximo_fin_de_mes: float = 0.0            # referencia para saber qué beneficio es retirable
    ultima_ejecucion: str = ""
    historial_mensual: dict[str, float] = field(default_factory=dict)  # mes -> capital al cierre
    maximo_freno: float = 0.0                 # máximo del capital desde el inicio o la última reactivación
    frenado_desde: str = ""                   # fecha en que saltó el freno ("" si no está frenado)
    exchange: str = "kraken"                  # exchange cuyos precios y comisiones se usan
    capital_maximo: float = 0.0               # modo real: real.capital_maximo con el que empezó

    @classmethod
    def nuevo(cls, cfg: Config, hoy: date, precios: dict[str, float]) -> "Estado":
        return cls(inicio=hoy.isoformat(), capital_inicial=cfg.capital_inicial, efectivo=cfg.capital_inicial,
                   unidades={par: 0.0 for par in cfg.pares}, precios_inicio=dict(precios),
                   maximo_fin_de_mes=cfg.capital_inicial, maximo_freno=cfg.capital_inicial,
                   exchange=cfg.exchange)

    def capital(self, precios: dict[str, float]) -> float:
        return self.efectivo + sum(u * precios[par] for par, u in self.unidades.items())


def paso_diario(estado: Estado, cierres: pd.DataFrame, precios: dict[str, float], hoy: date,
                p: Parametros, cfg: Config) -> list[dict]:
    """Un día de paper trading. Modifica `estado` y devuelve las operaciones hechas.

    `cierres`: velas diarias YA CERRADAS (índice fecha UTC, una columna por par).
    `precios`: precio actual de cada par, al que se ejecutan las órdenes simuladas.
    """
    if estado.ultima_ejecucion == hoy.isoformat():
        return []  # ya se ejecutó hoy
    pares = list(cierres.columns)
    precio = np.array([precios[par] for par in pares])
    capital = estado.capital(precios)

    mes = hoy.strftime("%Y-%m")
    if mes != estado.mes:
        if estado.mes:
            estado.historial_mensual[estado.mes] = capital
            estado.maximo_fin_de_mes = max(estado.maximo_fin_de_mes, capital)
        estado.mes, estado.capital_inicio_mes, estado.bloqueado = mes, capital, False

    stop_mensual = (not estado.bloqueado
                    and capital <= estado.capital_inicio_mes * (1 - cfg.riesgo.perdida_maxima_mensual))
    if stop_mensual:
        estado.bloqueado = True
    salta, reanuda = paso_freno(estado, cierres, capital, hoy, p, cfg)
    dias = (hoy - date.fromisoformat(estado.ultimo_rebalanceo)).days if estado.ultimo_rebalanceo else None
    toca = dias is None or dias >= p.rebalanceo_dias or stop_mensual or salta or reanuda

    operaciones: list[dict] = []
    if toca:
        pesos = pesos_objetivo(cierres, monedas_posibles(p, capital)).iloc[-1].reindex(pares).fillna(0.0).to_numpy()
        parado = estado.bloqueado or bool(estado.frenado_desde)
        deseado = np.zeros(len(pares)) if parado else pesos
        unidades = np.array([estado.unidades.get(par, 0.0) for par in pares])
        # El deslizamiento se aplica al precio: se compra algo más caro y se vende algo más barato.
        unidades, estado.efectivo, hechas = rebalancear(unidades, estado.efectivo, precio, deseado,
                                                        comision_de(cfg.exchange) + DESLIZAMIENTO)
        estado.unidades = dict(zip(pares, map(float, unidades)))
        estado.ultimo_rebalanceo = hoy.isoformat()
        motivo = ("freno" if salta else "fin del freno" if reanuda
                  else "stop mensual" if stop_mensual else "rebalanceo")
        operaciones = [{"fecha": hoy.isoformat(), "par": pares[j], "lado": lado, "precio": round(precio[j], 2),
                        "importe_eur": round(importe, 2), "peso_objetivo": round(float(deseado[j]), 4),
                        "motivo": motivo} for j, lado, importe in hechas]
    estado.ultima_ejecucion = hoy.isoformat()
    return operaciones


def paso_freno(estado: Estado, cierres: pd.DataFrame, capital: float, hoy: date, p: Parametros,
               cfg: Config) -> tuple[bool, bool]:
    """Actualiza el freno automático. Devuelve (salta hoy, se reanuda hoy). Misma lógica que el backtest."""
    freno = cfg.riesgo.freno
    if not freno.activo:
        return False, False
    if not estado.frenado_desde:
        estado.maximo_freno = max(estado.maximo_freno or estado.capital_inicial, capital)
        if capital <= estado.maximo_freno * (1 - freno.caida_maxima):
            estado.frenado_desde = hoy.isoformat()
            return True, False
        return False, False
    dias = (hoy - date.fromisoformat(estado.frenado_desde)).days
    if dias >= freno.pausa_dias and bool(mercado_permite_reanudar(cierres, p, freno.reactivar).iloc[-1]):
        estado.frenado_desde, estado.maximo_freno = "", capital
        return False, True
    return False, False


def texto_freno(estado: Estado, cfg: Config, capital: float) -> str:
    freno = cfg.riesgo.freno
    if not freno.activo:
        return "desactivado"
    if estado.frenado_desde:
        return (f"**ACTIVADO** desde el {estado.frenado_desde}: todo en euros. Vuelve solo cuando pasen "
                f"{freno.pausa_dias} días y el mercado mejore")
    maximo = max(estado.maximo_freno or estado.capital_inicial, capital)
    limite = maximo * (1 - freno.caida_maxima)
    return f"vigilando: salta si el capital baja de {limite:,.2f} EUR ({freno.caida_maxima:.0%} bajo {maximo:,.2f} EUR)"


# ---------------------------------------------------------------- E/S y resumen

def cargar_estado(carpeta: Path = CARPETA) -> Estado | None:
    ruta = carpeta / "estado.json"
    return Estado(**json.loads(ruta.read_text(encoding="utf-8"))) if ruta.exists() else None


def reiniciar_si_cambia_capital(cfg: Config, carpeta: Path = CARPETA) -> Estado | None:
    """Si `capital_inicial`, el exchange o la lista de monedas de config.yaml no coinciden con
    los de la simulación en curso, archiva la simulación anterior en `carpeta/anteriores/` y
    devuelve None para empezar otra desde cero."""
    estado = cargar_estado(carpeta)
    if (estado is None or (estado.capital_inicial == cfg.capital_inicial and estado.exchange == cfg.exchange
                           and set(estado.unidades) == set(cfg.pares))):
        return estado
    destino = carpeta / "anteriores" / f"{estado.inicio}_{estado.capital_inicial:g}eur_{estado.exchange}"
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ("estado.json", "diario.csv", "operaciones.csv", "RESUMEN.md"):
        if (carpeta / nombre).exists():
            (carpeta / nombre).replace(destino / nombre)
    return None


def guardar(estado: Estado, operaciones: list[dict], precios: dict[str, float], hoy: date,
            carpeta: Path = CARPETA) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "estado.json").write_text(json.dumps(asdict(estado), indent=2) + "\n", encoding="utf-8")
    _anexar_csv(carpeta / "operaciones.csv", operaciones)
    fila = {"fecha": hoy.isoformat(), "capital": round(estado.capital(precios), 2),
            "efectivo": round(estado.efectivo, 2),
            **{f"precio_{par.split('/')[0]}": precios[par] for par in estado.unidades},
            **{f"valor_{par.split('/')[0]}": round(u * precios[par], 2) for par, u in estado.unidades.items()}}
    _anexar_csv(carpeta / "diario.csv", [fila])


def _anexar_csv(ruta: Path, filas: list[dict]) -> None:
    if not filas:
        return
    nuevo = not ruta.exists()
    with ruta.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        if nuevo:
            w.writeheader()
        w.writerows(filas)


def senales(cierres: pd.DataFrame, p: Parametros) -> pd.DataFrame:
    """Para cada moneda, lo cerca que está de la señal de compra con el último cierre diario.

    La estrategia (bot/estrategia.py) solo considera una moneda si su cierre está por encima
    de su media de `media` días Y ha subido en los últimos `momentum` días.
    """
    media = cierres.rolling(p.media).mean().iloc[-1]
    hace = cierres.shift(p.momentum).iloc[-1]
    ultimo = cierres.iloc[-1]
    df = pd.DataFrame({"cierre": ultimo, "media": media, "vs_media": ultimo / media - 1,
                       "subida": ultimo / hace - 1})
    df["sobre_media"] = df["vs_media"] > 0
    df["sube"] = df["subida"] > 0
    df["en_tendencia"] = df["sobre_media"] & df["sube"]
    return df


def texto_senales(cierres: pd.DataFrame, p: Parametros, estado: Estado) -> list[str]:
    s = senales(cierres, p)
    si_no = lambda b: "sí" if b else "no"
    proximo = (date.fromisoformat(estado.ultimo_rebalanceo) + pd.Timedelta(days=p.rebalanceo_dias)).isoformat() \
        if estado.ultimo_rebalanceo else "hoy"
    l = ["", "## Cerca de comprar",
         "",
         f"Con el cierre del {cierres.index[-1]:%Y-%m-%d}. Una moneda puede comprarse si cumple las dos condiciones: "
         f"cierre por encima de su media de {p.media} días y subida en los últimos {p.momentum} días. "
         f"De las que las cumplen, el bot elige como mucho {p.max_monedas} (las que mejor suben para su riesgo). "
         f"Próxima revisión semanal: {proximo}.",
         "",
         f"| Moneda | Cierre | Media {p.media} d | Distancia a la media | Subida {p.momentum} d | ¿Sobre la media? | ¿Sube? | ¿Puede comprarse? |",
         "|---|---|---|---|---|---|---|---|"]
    for par, r in s.iterrows():
        if pd.isna(r.media) or pd.isna(r.subida):
            l.append(f"| {par} | {r.cierre:,.4g} | — | — | — | sin historia suficiente | | no |")
            continue
        d = 2 if r.cierre >= 10 else 4
        l.append(f"| {par} | {r.cierre:,.{d}f} | {r.media:,.{d}f} | {r.vs_media:+.1%} | {r.subida:+.1%} | "
                 f"{si_no(r.sobre_media)} | {si_no(r.sube)} | **{si_no(r.en_tendencia)}** |")
    l.append("")
    l.append(f"En tendencia: {int(s['en_tendencia'].sum())} de {len(s)}.")
    return l


def resumen(estado: Estado, precios: dict[str, float], carpeta: Path = CARPETA, cfg: Config | None = None,
            cierres: pd.DataFrame | None = None, p: Parametros | None = None) -> str:
    capital = estado.capital(precios)
    ref = np.mean([precios[par] / estado.precios_inicio[par] for par in estado.unidades]) * estado.capital_inicial
    retirable = max(0.0, capital - estado.maximo_fin_de_mes)
    mes_pct = capital / estado.capital_inicio_mes - 1 if estado.capital_inicio_mes else 0.0
    l = [
        "# Paper trading",
        "",
        f"Actualizado: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · en marcha desde {estado.inicio}",
        "",
        "| | |",
        "|---|---|",
        f"| Capital simulado | **{capital:,.2f} EUR** |",
        f"| Rentabilidad desde el inicio | {capital / estado.capital_inicial - 1:+.2%} |",
        f"| Comprar y mantener (referencia) | {ref / estado.capital_inicial - 1:+.2%} |",
        f"| Este mes | {mes_pct:+.2%}{' (límite mensual alcanzado: en euros hasta el mes que viene)' if estado.bloqueado else ''} |",
        f"| Beneficio retirable (sobre el máximo de cierre de mes) | {retirable:,.2f} EUR |",
        f"| Euros sin invertir | {estado.efectivo:,.2f} EUR |",
        *([f"| Freno automático | {texto_freno(estado, cfg, capital)} |"] if cfg else []),
        "",
        "## Cartera",
        "",
        "| Moneda | Cantidad | Precio | Valor | % del capital |",
        "|---|---|---|---|---|",
    ]
    en_cartera = {par: u for par, u in estado.unidades.items() if u * precios[par] >= 0.01}
    for par, u in en_cartera.items():
        v = u * precios[par]
        l.append(f"| {par} | {u:.6f} | {precios[par]:,.2f} | {v:,.2f} EUR | {v / capital:.1%} |")
    if not en_cartera:
        l.append("| (todo en euros) | | | | |")
    l += ["", "Monedas candidatas: " + ", ".join(par.split("/")[0] for par in estado.unidades)]
    if cierres is not None and p is not None and len(cierres):
        l += texto_senales(cierres, monedas_posibles(p, capital), estado)
    if estado.historial_mensual:
        l += ["", "## Meses cerrados", "", "| Mes | Capital al cierre | Rentabilidad |", "|---|---|---|"]
        previo = estado.capital_inicial
        for mes, cap in estado.historial_mensual.items():
            l.append(f"| {mes} | {cap:,.2f} EUR | {cap / previo - 1:+.2%} |")
            previo = cap
    ops = carpeta / "operaciones.csv"
    if ops.exists():
        ultimas = pd.read_csv(ops).tail(10)
        l += ["", "## Últimas operaciones", "", "| Fecha | Par | Lado | Precio | Importe | Motivo |",
              "|---|---|---|---|---|---|"]
        l += [f"| {r.fecha} | {r.par} | {r.lado} | {r.precio:,.2f} | {r.importe_eur:,.2f} EUR | {r.motivo} |"
              for r in ultimas.itertuples()]
    l.append("")
    return "\n".join(l)


def cierres_exchange(exchange, pares: list[str], dias: int = 200) -> pd.DataFrame:
    """Velas diarias cerradas del exchange (se descarta la de hoy, que aún no ha cerrado).

    Una moneda con menos historia tiene huecos al principio: no se elige hasta tener bastante."""
    hoy = pd.Timestamp.now(tz="UTC").normalize()
    series = {}
    for par in pares:
        velas = exchange.fetch_ohlcv(par, "1d", limit=dias)
        df = pd.DataFrame(velas, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df.index = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
        series[par] = df.loc[df.index < hoy, "close"]
    return pd.DataFrame(series).dropna(how="all")


cierres_kraken = cierres_exchange  # nombre antiguo


def comprobar_pares(exchange, pares: list[str]) -> None:
    """Para con un mensaje claro si alguna moneda de config.yaml no cotiza en el exchange."""
    exchange.load_markets()
    mercados = getattr(exchange, "markets", None)
    if not mercados:
        return
    faltan = [par for par in pares if par not in mercados]
    if faltan:
        raise SystemExit(f"{', '.join(faltan)} no cotiza(n) en {exchange.id}: quítalos de `pares` en config.yaml")


def ejecutar(cfg: Config, p: Parametros, exchange, carpeta: Path = CARPETA) -> str:
    from .exchange import precio_actual

    hoy = datetime.now(timezone.utc).date()
    comprobar_pares(exchange, cfg.pares)
    cierres = cierres_exchange(exchange, cfg.pares, dias=max(200, p.dias_minimos + 10))
    precios = {par: precio_actual(exchange, par) for par in cfg.pares}
    estado = reiniciar_si_cambia_capital(cfg, carpeta) or Estado.nuevo(cfg, hoy, precios)
    operaciones = paso_diario(estado, cierres, precios, hoy, p, cfg)
    guardar(estado, operaciones, precios, hoy, carpeta)
    texto = resumen(estado, precios, carpeta, cfg, cierres, p)
    (carpeta / "RESUMEN.md").write_text(texto, encoding="utf-8")
    return texto
