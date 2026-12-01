# ¿Mejor que el bot elija las monedas? Backtest

Exchange: Bitstamp · comisión orden límite 0.30% + 0.05% de margen · capital 55 € · mismos frenos de riesgo (pérdida mensual 6%, freno 20% desde el máximo).

Monedas candidatas (desde cuándo hay datos): BTC (2018-09), ETH (2018-09), LTC (2018-09), XRP (2018-09), SOL (2022-08), ADA (2021-11), LINK (2020-10), DOT (2022-08), AVAX (2022-03), DOGE (2022-12), BCH (2018-09), XLM (2020-05)

## Prueba limpia (dic-2022 a hoy)

Comprar y mantener BTC+ETH+LTC: +14.9% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +18.0% | -23% | 0.77 | 39% | -10.6% | 31 |
| Selección entre 12, máx. 2 monedas | +36.3% | -32% | 1.09 | 33% | -11.8% | 49 |
| Selección entre 12, máx. 3 monedas | +31.0% | -33% | 1.04 | 31% | -11.6% | 58 |
| Selección entre 12, máx. 4 monedas | +16.0% | -30% | 0.70 | 27% | -11.7% | 48 |
| Selección entre 12, máx. 5 monedas | -3.0% | -20% | -0.32 | 4% | -6.5% | 9 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +13.0% | -20% | 0.80 | 35% | -7.2% | 36 |
| Selección entre 12, máx. 3, momentum 30 días | -8.1% | -45% | -0.26 | 31% | -11.7% | 53 |
| Selección entre 12, máx. 3, momentum 90 días | -0.3% | -33% | 0.11 | 29% | -11.6% | 46 |

## Antes (2018 a nov-2022)

Comprar y mantener BTC+ETH+LTC: +62.8% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +50.8% | -27% | 1.39 | 48% | -10.9% | 39 |
| Selección entre 12, máx. 2 monedas | +51.6% | -30% | 1.31 | 40% | -11.9% | 46 |
| Selección entre 12, máx. 3 monedas | +39.8% | -37% | 1.19 | 42% | -10.7% | 52 |
| Selección entre 12, máx. 4 monedas | +46.2% | -40% | 1.26 | 40% | -17.6% | 62 |
| Selección entre 12, máx. 5 monedas | +16.7% | -38% | 0.71 | 38% | -10.1% | 45 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +25.8% | -27% | 1.16 | 44% | -8.0% | 44 |
| Selección entre 12, máx. 3, momentum 30 días | +43.2% | -38% | 1.15 | 50% | -15.4% | 72 |
| Selección entre 12, máx. 3, momentum 90 días | +36.8% | -36% | 1.12 | 33% | -10.0% | 46 |

## Todo el histórico

Comprar y mantener BTC+ETH+LTC: +36.6% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +28.7% | -31% | 1.01 | 41% | -10.9% | 39 |
| Selección entre 12, máx. 2 monedas | +23.5% | -56% | 0.80 | 34% | -14.5% | 50 |
| Selección entre 12, máx. 3 monedas | +24.7% | -43% | 0.86 | 34% | -11.9% | 63 |
| Selección entre 12, máx. 4 monedas | +27.8% | -52% | 0.93 | 33% | -17.6% | 73 |
| Selección entre 12, máx. 5 monedas | +12.6% | -47% | 0.58 | 31% | -12.7% | 63 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +12.2% | -41% | 0.65 | 35% | -11.9% | 56 |
| Selección entre 12, máx. 3, momentum 30 días | +25.0% | -50% | 0.82 | 44% | -15.4% | 81 |
| Selección entre 12, máx. 3, momentum 90 días | +16.2% | -48% | 0.65 | 26% | -14.6% | 54 |

## Qué monedas compró (prueba limpia, máx. 3)

BTC (17), ETH (15), SOL (15), LINK (15), BCH (10), XLM (9), ADA (9), LTC (8), AVAX (7), XRP (6), DOGE (5)

## Avisos

- Sesgo de supervivencia: las candidatas son monedas que hoy siguen siendo grandes. El pasado favorece algo a la selección; en real, espera algo menos.
- Ningún resultado pasado garantiza resultados futuros.
