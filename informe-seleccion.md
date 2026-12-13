# ¿Mejor que el bot elija las monedas? Backtest

Exchange: Bitstamp · comisión orden límite 0.30% + 0.05% de margen · capital 55 € · mismos frenos de riesgo (pérdida mensual 6%, freno 20% desde el máximo).

Monedas candidatas (desde cuándo hay datos): BTC (2018-09), ETH (2018-09), LTC (2018-09), XRP (2018-09), SOL (2022-08), ADA (2021-11), LINK (2020-10), DOT (2022-08), AVAX (2022-03), DOGE (2022-12), BCH (2018-09), XLM (2020-05)

## Prueba limpia (dic-2022 a hoy)

Comprar y mantener BTC+ETH+LTC: +9.6% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +17.8% | -23% | 0.77 | 39% | -10.6% | 31 |
| Selección entre 12, máx. 2 monedas | +36.0% | -32% | 1.09 | 33% | -11.8% | 48 |
| Selección entre 12, máx. 3 monedas | +30.7% | -33% | 1.04 | 31% | -11.6% | 57 |
| Selección entre 12, máx. 4 monedas | +15.8% | -30% | 0.70 | 27% | -11.7% | 47 |
| Selección entre 12, máx. 5 monedas | -3.0% | -20% | -0.32 | 4% | -6.5% | 9 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +12.8% | -20% | 0.80 | 35% | -7.2% | 36 |
| Selección entre 12, máx. 3, momentum 30 días | -8.0% | -45% | -0.26 | 31% | -11.7% | 53 |
| Selección entre 12, máx. 3, momentum 90 días | -0.3% | -33% | 0.11 | 29% | -11.6% | 45 |

## Antes (2018 a nov-2022)

Comprar y mantener BTC+ETH+LTC: +62.1% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +38.4% | -33% | 1.20 | 48% | -12.3% | 35 |
| Selección entre 12, máx. 2 monedas | +32.6% | -50% | 0.95 | 42% | -17.3% | 43 |
| Selección entre 12, máx. 3 monedas | +33.1% | -48% | 0.97 | 42% | -11.6% | 54 |
| Selección entre 12, máx. 4 monedas | +42.7% | -38% | 1.19 | 44% | -12.5% | 62 |
| Selección entre 12, máx. 5 monedas | +36.7% | -39% | 1.13 | 40% | -12.9% | 59 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +22.5% | -33% | 1.03 | 44% | -9.0% | 44 |
| Selección entre 12, máx. 3, momentum 30 días | +44.7% | -43% | 1.15 | 48% | -13.4% | 68 |
| Selección entre 12, máx. 3, momentum 90 días | +19.3% | -48% | 0.72 | 27% | -12.7% | 46 |

## Todo el histórico

Comprar y mantener BTC+ETH+LTC: +33.1% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +27.0% | -36% | 0.98 | 39% | -12.3% | 36 |
| Selección entre 12, máx. 2 monedas | +17.6% | -53% | 0.65 | 38% | -17.6% | 46 |
| Selección entre 12, máx. 3 monedas | +22.4% | -48% | 0.79 | 36% | -12.8% | 57 |
| Selección entre 12, máx. 4 monedas | +32.9% | -43% | 1.05 | 39% | -14.5% | 71 |
| Selección entre 12, máx. 5 monedas | +30.7% | -42% | 1.03 | 36% | -14.6% | 76 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +15.7% | -44% | 0.79 | 40% | -9.4% | 57 |
| Selección entre 12, máx. 3, momentum 30 días | +29.5% | -54% | 0.91 | 44% | -16.1% | 80 |
| Selección entre 12, máx. 3, momentum 90 días | +8.3% | -59% | 0.42 | 26% | -18.2% | 49 |

## Qué monedas compró (prueba limpia, máx. 3)

BTC (17), ETH (15), SOL (15), LINK (15), BCH (10), XLM (9), ADA (9), LTC (8), AVAX (7), XRP (6), DOGE (5)

## Avisos

- Sesgo de supervivencia: las candidatas son monedas que hoy siguen siendo grandes. El pasado favorece algo a la selección; en real, espera algo menos.
- Ningún resultado pasado garantiza resultados futuros.
