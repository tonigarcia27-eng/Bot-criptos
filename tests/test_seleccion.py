import numpy as np
import pandas as pd

from bot.backtest import comprar_y_mantener, ejecutar
from bot.config import Riesgo
from bot.estrategia import Parametros, mercado_permite_reanudar, pesos_objetivo, seleccion
from sinteticos import cierres


def _mercado(subidas: dict[str, float], ruido: float = 0.01, dias: int = 300, semilla: int = 0) -> pd.DataFrame:
    fechas = pd.date_range("2020-01-01", periods=dias, tz="UTC")
    rng = np.random.default_rng(semilla)
    return pd.DataFrame({m: 100 * np.exp(np.cumsum(s + rng.normal(0, ruido, dias)))
                         for m, s in subidas.items()}, index=fechas)


def test_elige_las_que_mas_suben_respecto_a_su_riesgo():
    c = _mercado({"A/EUR": 0.004, "B/EUR": 0.008, "C/EUR": 0.012, "D/EUR": 0.016, "E/EUR": -0.01})
    elegidas = seleccion(c, Parametros(max_monedas=2)).iloc[-1]
    assert set(elegidas[elegidas].index) == {"C/EUR", "D/EUR"}


def test_con_tres_candidatas_y_tres_huecos_es_la_estrategia_de_siempre():
    c = cierres()
    p = Parametros()
    antes = (c > c.rolling(p.media).mean()) & (c / c.shift(p.momentum) - 1 > 0)
    assert (seleccion(c, p) == antes).all().all()


def test_nunca_mas_de_max_monedas_ni_mas_de_su_parte():
    c = _mercado({f"M{i}/EUR": 0.002 * i for i in range(8)}, dias=500, semilla=3)
    w = pesos_objetivo(c, Parametros(max_monedas=3))
    assert ((w > 0).sum(axis=1) <= 3).all()
    assert (w <= 1 / 3 + 1e-12).all().all() and (w.sum(axis=1) <= 1 + 1e-9).all()


def test_moneda_sin_historia_no_se_elige_y_el_backtest_no_falla():
    c = _mercado({"A/EUR": 0.005, "B/EUR": 0.006, "N/EUR": 0.03}, dias=400)
    c.loc[c.index[:250], "N/EUR"] = np.nan   # empieza a cotizar el día 250
    p = Parametros(max_monedas=2)
    w = pesos_objetivo(c, p)
    assert (w["N/EUR"].iloc[:250 + p.media - 1] == 0).all()
    r = ejecutar(c, p, Riesgo(), 200.0, desde=c.index[60])
    assert np.isfinite(r.curva).all() and r.curva.iloc[-1] > 0
    assert list(comprar_y_mantener(c).dropna().index) == list(c.index)


def test_reactivacion_amplia_pide_la_mitad_de_las_candidatas():
    c = _mercado({f"M{i}/EUR": (0.01 if i < 3 else -0.01) for i in range(8)})
    # solo 3 de 8 en tendencia: no basta (con 3 candidatas habría bastado con 2)
    assert not mercado_permite_reanudar(c, Parametros(), "amplia").iloc[-1]
    assert mercado_permite_reanudar(c.iloc[:, :3], Parametros(), "amplia").iloc[-1]


def test_con_poco_capital_tiene_menos_monedas_para_respetar_el_minimo_de_orden():
    from bot.paper import monedas_posibles

    p = Parametros(max_monedas=5)
    assert monedas_posibles(p, 60).max_monedas == 4
    assert monedas_posibles(p, 200).max_monedas == 5
    assert monedas_posibles(p, 10).max_monedas == 1
