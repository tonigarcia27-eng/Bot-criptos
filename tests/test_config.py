import pytest

from bot.config import cargar_config


def test_config_por_defecto_es_valida():
    cfg = cargar_config()
    assert cfg.modo in {"paper", "real"}
    assert cfg.exchange == "bitstamp"
    assert {"BTC", "ETH", "LTC"} <= {p.split("/")[0] for p in cfg.pares}


@pytest.mark.parametrize("pares,texto", [
    ("[BTC/EUR, USDT/EUR]", "USDT"),        # moneda estable
    ("[BTC/EUR, ETH/USD]", "EUR"),          # solo pares contra euros
    ("[BTC/EUR, BTC/EUR]", "repetidos"),
    ("[]", "vacío"),
])
def test_rechaza_monedas_no_permitidas(tmp_path, pares, texto):
    ruta = tmp_path / "config.yaml"
    ruta.write_text(f"pares: {pares}\n")
    with pytest.raises(ValueError, match=texto):
        cargar_config(ruta)


def test_rechaza_exchange_desconocido(tmp_path):
    ruta = tmp_path / "config.yaml"
    ruta.write_text("exchange: binance\n")
    with pytest.raises(ValueError, match="exchange"):
        cargar_config(ruta)


def test_rechaza_riesgo_excesivo(tmp_path):
    ruta = tmp_path / "config.yaml"
    ruta.write_text("riesgo:\n  perdida_maxima_mensual: 0.9\n")
    with pytest.raises(ValueError):
        cargar_config(ruta)
