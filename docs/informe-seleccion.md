# ¿Mejor que el bot elija las monedas? Backtest

## Conclusión

- **Elegida: selección entre 12 monedas, máximo 5 a la vez (20% del capital en cada una).**
  Es la única opción que gana a la actual (solo BTC, ETH y LTC) en los tres tramos, con una
  caída máxima parecida o menor: en la prueba limpia (dic-2022 a hoy) **+37,5% al año con una
  caída máxima del -26%**, frente a +14,8% y -23% de la actual.
- Con máximo 2 o 3 monedas el resultado es muy irregular (gana en un tramo y pierde en otro):
  concentrar en pocas monedas pequeñas sube el riesgo. Repartir en 5 lo baja.
- Cambiar los días del momentum (30 o 90 en vez de 60) cambia mucho el resultado. Eso indica
  que la estrategia es sensible y que **los resultados futuros pueden ser bastante peores**.
- Opera más (unas 90 operaciones al año en vez de 40); las comisiones de Bitstamp ya están incluidas.
- Sesgo de supervivencia: las 12 candidatas son monedas que hoy siguen siendo grandes. En
  2018 no se sabía cuáles iban a sobrevivir, así que el pasado favorece a la selección.
  Espera menos de lo que dicen las tablas.

Generado con `python -m bot seleccion` (Actions → Estudio de selección de monedas).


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
