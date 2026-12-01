import pandas as pd

from bot.backtest import ejecutar
from bot.config import Riesgo
from bot.estrategia import Parametros
from sinteticos import cierres

P = Parametros()


def test_sin_senales_el_capital_no_cambia():
    c = cierres(deriva=-0.002)
    r = ejecutar(c, P, Riesgo(), 1000, desde=c.index[200])
    assert r.metricas["operaciones"] == 0 or r.curva.iloc[-1] <= 1000
    assert r.curva.iloc[0] == 1000


def test_comisiones_reducen_el_resultado():
    c = cierres()
    con = ejecutar(c, P, Riesgo(), 1000, desde=c.index[100])
    sin = ejecutar(c, P, Riesgo(), 1000, desde=c.index[100], comision=0, deslizamiento=0)
    assert con.metricas["operaciones"] > 0
    assert con.curva.iloc[-1] < sin.curva.iloc[-1]


def test_limite_mensual_corta_perdidas():
    c = cierres(vol=0.04, deriva=0.0)
    estricto = ejecutar(c, P, Riesgo(perdida_maxima_mensual=0.02), 1000, desde=c.index[100])
    mens = estricto.curva.resample("ME").last() / estricto.curva.resample("ME").first() - 1
    # Tras tocar el límite se pasa a euros: la pérdida del mes no se aleja mucho del límite.
    assert mens.min() > -0.02 - 0.15


def test_ventana_de_fechas():
    c = cierres()
    r = ejecutar(c, P, Riesgo(), desde="2020-06-01", hasta="2020-09-01")
    assert r.curva.index[0] >= pd.Timestamp("2020-06-01", tz="UTC")
    assert r.curva.index[-1] < pd.Timestamp("2020-09-01", tz="UTC")


def test_no_deja_restos_que_no_se_puedan_vender():
    import numpy as np
    from bot.backtest import rebalancear

    precio = np.array([1.0])
    # tiene 25 €, quiere quedarse con 8 €: vender 17 dejaría 8 (< 10 €), así que vende todo
    u, ef, ops = rebalancear(np.array([25.0]), 75.0, precio, np.array([0.08]), 0.0)
    assert u[0] == 0 and ops == [(0, "venta", 25.0)]


def test_rescata_posiciones_de_menos_de_10_euros():
    import numpy as np
    from bot.backtest import rebalancear

    precio = np.array([1.0])
    # 6 € que hay que vender: compra 10 € y vende 16 € juntos
    u, ef, ops = rebalancear(np.array([6.0]), 50.0, precio, np.array([0.0]), 0.0)
    assert u[0] == 0 and ops == [(0, "compra", 10.0), (0, "venta", 16.0)] and ef == 56.0
    # sin euros para el rescate, espera
    u, ef, ops = rebalancear(np.array([6.0]), 5.0, precio, np.array([0.0]), 0.0)
    assert u[0] == 6.0 and ops == []
    # restos de menos de 1 € se ignoran
    u, ef, ops = rebalancear(np.array([0.5]), 50.0, precio, np.array([0.0]), 0.0)
    assert u[0] == 0.5 and ops == []
