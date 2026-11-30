# ¿Mejor que el bot elija las monedas? Backtest

## Conclusión

- **Elegida: selección entre 12 monedas, máximo 5 a la vez, y como mínimo 15 € por moneda.**
  Con 60 € eso son **4 monedas como máximo**; a partir de 75 €, 5.
- Por qué el mínimo: Bitstamp no acepta órdenes de menos de **10 €**. Con 60 € repartidos en 5
  monedas, muchas órdenes no llegan y el bot se queda a medias (en el backtest con 60 € y 5 monedas
  pierde un -5% al año en la prueba limpia por eso).
- **Con 60 € y máximo 4**: en la prueba limpia (dic-2022 a hoy) **+24,7% al año, caída máxima -27%**,
  frente a +17,3% y -23% usando solo BTC, ETH y LTC. Antes de 2022 también gana (+34,9% frente a +31,1%),
  pero en el histórico completo empata (+24,7% frente a +25,0%) **con más caída (-48% frente a -40%)**.
- **Con 200 € y máximo 5** el resultado era claramente mejor (+37,5% al año, caída -26% en la prueba limpia):
  con más capital la selección funciona mejor porque reparte en más monedas.
- Cambiar los días del momentum (30 o 90 en vez de 60) cambia mucho el resultado: la estrategia es
  sensible y **los resultados futuros pueden ser bastante peores**.
- Sesgo de supervivencia: las 12 candidatas son monedas que hoy siguen siendo grandes. Espera menos
  de lo que dicen las tablas.

Generado con `python -m bot seleccion` (Actions → Estudio de selección de monedas).

# Con 60 € (el capital actual)

Exchange: Bitstamp · comisión orden límite 0.30% + 0.05% de margen · capital 60 € · mismos frenos de riesgo (pérdida mensual 6%, freno 20% desde el máximo).

Monedas candidatas (desde cuándo hay datos): BTC (2018-09), ETH (2018-09), LTC (2018-09), XRP (2018-09), SOL (2022-08), ADA (2021-11), LINK (2020-10), DOT (2022-08), AVAX (2022-03), DOGE (2022-12), BCH (2018-09), XLM (2020-05)

## Prueba limpia (dic-2022 a hoy)

Comprar y mantener BTC+ETH+LTC: +14.1% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +17.3% | -23% | 0.75 | 38% | -11.1% | 31 |
| Selección entre 12, máx. 2 monedas | +35.2% | -32% | 1.08 | 33% | -11.8% | 48 |
| Selección entre 12, máx. 3 monedas | +33.9% | -32% | 1.11 | 33% | -11.6% | 59 |
| Selección entre 12, máx. 4 monedas | +24.7% | -27% | 0.93 | 31% | -11.7% | 56 |
| Selección entre 12, máx. 5 monedas | -5.3% | -27% | -0.55 | 4% | -9.2% | 14 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +17.0% | -24% | 0.89 | 33% | -7.2% | 43 |
| Selección entre 12, máx. 3, momentum 30 días | -7.0% | -49% | -0.14 | 31% | -11.7% | 60 |
| Selección entre 12, máx. 3, momentum 90 días | -1.5% | -33% | 0.07 | 29% | -11.6% | 48 |

## Antes (2018 a nov-2022)

Comprar y mantener BTC+ETH+LTC: +59.9% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +31.1% | -40% | 0.99 | 40% | -12.9% | 34 |
| Selección entre 12, máx. 2 monedas | +37.4% | -37% | 1.05 | 44% | -11.6% | 44 |
| Selección entre 12, máx. 3 monedas | +29.9% | -47% | 0.91 | 42% | -18.3% | 53 |
| Selección entre 12, máx. 4 monedas | +34.9% | -41% | 1.03 | 40% | -19.5% | 50 |
| Selección entre 12, máx. 5 monedas | +27.8% | -35% | 0.93 | 40% | -11.0% | 49 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +14.0% | -27% | 0.75 | 44% | -12.5% | 33 |
| Selección entre 12, máx. 3, momentum 30 días | +48.7% | -31% | 1.29 | 46% | -9.8% | 66 |
| Selección entre 12, máx. 3, momentum 90 días | +27.3% | -29% | 0.95 | 29% | -10.1% | 38 |

## Todo el histórico

Comprar y mantener BTC+ETH+LTC: +35.0% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +25.0% | -40% | 0.91 | 38% | -12.9% | 36 |
| Selección entre 12, máx. 2 monedas | +22.8% | -50% | 0.78 | 40% | -11.6% | 47 |
| Selección entre 12, máx. 3 monedas | +17.3% | -49% | 0.66 | 34% | -18.3% | 57 |
| Selección entre 12, máx. 4 monedas | +24.7% | -48% | 0.86 | 36% | -19.5% | 62 |
| Selección entre 12, máx. 5 monedas | +26.9% | -41% | 0.96 | 37% | -11.0% | 65 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +12.9% | -38% | 0.69 | 40% | -12.5% | 48 |
| Selección entre 12, máx. 3, momentum 30 días | +31.4% | -44% | 1.00 | 41% | -12.9% | 77 |
| Selección entre 12, máx. 3, momentum 90 días | +15.3% | -48% | 0.65 | 23% | -10.6% | 47 |

## Qué monedas compró (prueba limpia, máx. 3)

BTC (17), SOL (16), ETH (15), LINK (13), BCH (10), ADA (10), XLM (9), AVAX (7), LTC (6), XRP (6), DOGE (4), DOT (1)

## Avisos

- Sesgo de supervivencia: las candidatas son monedas que hoy siguen siendo grandes. El pasado favorece algo a la selección; en real, espera algo menos.
- Ningún resultado pasado garantiza resultados futuros.

# Con 200 €

Exchange: Bitstamp · comisión orden límite 0.30% + 0.05% de margen · capital 200 € · mismos frenos de riesgo (pérdida mensual 6%, freno 20% desde el máximo).

Monedas candidatas (desde cuándo hay datos): BTC (2018-09), ETH (2018-09), LTC (2018-09), XRP (2018-09), SOL (2022-08), ADA (2021-11), LINK (2020-10), DOT (2022-08), AVAX (2022-03), DOGE (2022-12), BCH (2018-09), XLM (2020-05)

## Prueba limpia (dic-2022 a hoy)

Comprar y mantener BTC+ETH+LTC: +14.1% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +14.8% | -23% | 0.69 | 35% | -11.5% | 38 |
| Selección entre 12, máx. 2 monedas | +34.6% | -34% | 1.06 | 33% | -11.8% | 57 |
| Selección entre 12, máx. 3 monedas | +30.0% | -35% | 1.02 | 33% | -11.6% | 75 |
| Selección entre 12, máx. 4 monedas | +35.6% | -28% | 1.17 | 31% | -10.6% | 84 |
| Selección entre 12, máx. 5 monedas | +37.5% | -26% | 1.25 | 33% | -11.0% | 92 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +12.2% | -33% | 0.64 | 38% | -10.3% | 77 |
| Selección entre 12, máx. 3, momentum 30 días | +9.1% | -42% | 0.43 | 33% | -9.6% | 88 |
| Selección entre 12, máx. 3, momentum 90 días | +2.9% | -41% | 0.24 | 27% | -11.6% | 61 |

## Antes (2018 a nov-2022)

Comprar y mantener BTC+ETH+LTC: +59.9% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +35.9% | -38% | 1.10 | 42% | -12.9% | 49 |
| Selección entre 12, máx. 2 monedas | +34.5% | -39% | 1.00 | 42% | -11.1% | 53 |
| Selección entre 12, máx. 3 monedas | +23.1% | -46% | 0.77 | 40% | -18.3% | 67 |
| Selección entre 12, máx. 4 monedas | +34.5% | -38% | 1.02 | 40% | -19.5% | 70 |
| Selección entre 12, máx. 5 monedas | +40.8% | -30% | 1.20 | 44% | -11.0% | 73 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +19.9% | -27% | 0.88 | 42% | -12.5% | 59 |
| Selección entre 12, máx. 3, momentum 30 días | +44.7% | -31% | 1.19 | 44% | -11.1% | 76 |
| Selección entre 12, máx. 3, momentum 90 días | +36.3% | -30% | 1.14 | 31% | -10.6% | 58 |

## Todo el histórico

Comprar y mantener BTC+ETH+LTC: +35.0% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +24.4% | -40% | 0.90 | 38% | -12.9% | 48 |
| Selección entre 12, máx. 2 monedas | +21.6% | -50% | 0.76 | 39% | -11.1% | 54 |
| Selección entre 12, máx. 3 monedas | +14.2% | -49% | 0.58 | 33% | -18.3% | 68 |
| Selección entre 12, máx. 4 monedas | +23.0% | -51% | 0.82 | 35% | -19.5% | 76 |
| Selección entre 12, máx. 5 monedas | +33.2% | -38% | 1.11 | 39% | -11.0% | 82 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +13.8% | -40% | 0.70 | 39% | -12.5% | 71 |
| Selección entre 12, máx. 3, momentum 30 días | +29.8% | -45% | 0.94 | 40% | -12.9% | 84 |
| Selección entre 12, máx. 3, momentum 90 días | +18.9% | -43% | 0.75 | 24% | -10.7% | 63 |

## Qué monedas compró (prueba limpia, máx. 3)

SOL (24), ETH (20), BTC (20), BCH (16), XLM (15), LINK (15), ADA (10), LTC (9), AVAX (8), XRP (8), DOGE (6), DOT (1)

## Avisos

- Sesgo de supervivencia: las candidatas son monedas que hoy siguen siendo grandes. El pasado favorece algo a la selección; en real, espera algo menos.
- Ningún resultado pasado garantiza resultados futuros.
