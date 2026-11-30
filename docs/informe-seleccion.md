# ¿Mejor que el bot elija las monedas? Backtest

## Conclusión

- **Elegida: selección entre 12 monedas, máximo 5 a la vez, y como mínimo 15 € por moneda.**
  Con 50 € eso son **3 monedas como máximo**; desde 60 €, 4; desde 75 €, 5.
- Por qué el mínimo: Bitstamp no acepta órdenes de menos de **10 €**. Con 50 € repartidos en 4 o 5
  monedas, casi ninguna orden llega al mínimo y el bot apenas opera (ver las filas de máx. 4 y 5 abajo).
- **Con 50 € y máximo 3**: en la prueba limpia (dic-2022 a hoy) **+34,8% al año, caída máxima -32%**,
  frente a +18,2% y -23% usando solo BTC, ETH y LTC. Antes de 2022 también gana (+29,6% frente a +22,7%),
  pero **con más caída (-45% frente a -33%)**, y en el histórico completo pierde: +17,9% frente a +21,0%,
  con una caída del -50% frente a -38%.
- Es decir: con 50 € la selección **puede ganar más, pero arriesga más** que quedarse en BTC, ETH y LTC.
  Con 200 € y máximo 5 el resultado era más sólido (+37,5% al año y -26% de caída en la prueba limpia).
- Cambiar los días del momentum (30 o 90 en vez de 60) cambia mucho el resultado: la estrategia es
  sensible y **los resultados futuros pueden ser bastante peores**.
- Sesgo de supervivencia: las 12 candidatas son monedas que hoy siguen siendo grandes. Espera menos
  de lo que dicen las tablas.

Generado con `python -m bot seleccion` (Actions → Estudio de selección de monedas).

# Con 50 € (el capital actual)

Exchange: Bitstamp · comisión orden límite 0.30% + 0.05% de margen · capital 50 € · mismos frenos de riesgo (pérdida mensual 6%, freno 20% desde el máximo).

Monedas candidatas (desde cuándo hay datos): BTC (2018-09), ETH (2018-09), LTC (2018-09), XRP (2018-09), SOL (2022-08), ADA (2021-11), LINK (2020-10), DOT (2022-08), AVAX (2022-03), DOGE (2022-12), BCH (2018-09), XLM (2020-05)

## Prueba limpia (dic-2022 a hoy)

Comprar y mantener BTC+ETH+LTC: +14.1% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +18.2% | -23% | 0.78 | 40% | -11.5% | 30 |
| Selección entre 12, máx. 2 monedas | +38.1% | -32% | 1.13 | 33% | -11.8% | 47 |
| Selección entre 12, máx. 3 monedas | +34.8% | -32% | 1.12 | 33% | -11.6% | 55 |
| Selección entre 12, máx. 4 monedas | -6.5% | -29% | -0.69 | 2% | -10.7% | 12 |
| Selección entre 12, máx. 5 monedas | -0.8% | -4% | -0.82 | 0% | -3.1% | 1 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +14.4% | -19% | 0.87 | 35% | -7.2% | 33 |
| Selección entre 12, máx. 3, momentum 30 días | -9.2% | -41% | -0.34 | 25% | -8.9% | 50 |
| Selección entre 12, máx. 3, momentum 90 días | +2.0% | -33% | 0.21 | 27% | -11.6% | 42 |

## Antes (2018 a nov-2022)

Comprar y mantener BTC+ETH+LTC: +59.9% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +22.7% | -33% | 0.80 | 42% | -13.9% | 28 |
| Selección entre 12, máx. 2 monedas | +36.4% | -38% | 1.05 | 44% | -11.6% | 41 |
| Selección entre 12, máx. 3 monedas | +29.6% | -45% | 0.91 | 42% | -18.3% | 48 |
| Selección entre 12, máx. 4 monedas | +26.7% | -36% | 0.89 | 38% | -13.8% | 47 |
| Selección entre 12, máx. 5 monedas | +26.0% | -36% | 0.91 | 40% | -11.0% | 39 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +14.4% | -29% | 0.78 | 42% | -12.5% | 27 |
| Selección entre 12, máx. 3, momentum 30 días | +51.7% | -31% | 1.33 | 46% | -9.8% | 64 |
| Selección entre 12, máx. 3, momentum 90 días | +34.2% | -29% | 1.09 | 31% | -10.1% | 39 |

## Todo el histórico

Comprar y mantener BTC+ETH+LTC: +35.0% al año

| Opción | Al año | Peor caída | Sharpe | Meses + | Peor mes | Operaciones/año |
|---|---|---|---|---|---|---|
| Actual: BTC, ETH y LTC | +21.0% | -38% | 0.80 | 39% | -13.9% | 31 |
| Selección entre 12, máx. 2 monedas | +22.6% | -49% | 0.79 | 39% | -11.6% | 44 |
| Selección entre 12, máx. 3 monedas | +17.9% | -50% | 0.67 | 34% | -18.3% | 54 |
| Selección entre 12, máx. 4 monedas | +19.3% | -45% | 0.74 | 34% | -14.9% | 57 |
| Selección entre 12, máx. 5 monedas | +27.4% | -43% | 1.00 | 37% | -11.0% | 58 |
| Selección entre 12, máx. 3, más prudente (vol 30%) | +10.7% | -41% | 0.61 | 39% | -12.5% | 42 |
| Selección entre 12, máx. 3, momentum 30 días | +32.5% | -45% | 1.01 | 41% | -12.9% | 75 |
| Selección entre 12, máx. 3, momentum 90 días | +17.3% | -48% | 0.70 | 24% | -10.6% | 49 |

## Qué monedas compró (prueba limpia, máx. 3)

BTC (17), ETH (15), SOL (14), LINK (11), BCH (9), XLM (9), ADA (9), LTC (8), XRP (7), AVAX (5), DOGE (4)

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
