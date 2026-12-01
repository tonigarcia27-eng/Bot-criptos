# Bot-criptos

Bot de trading de criptomonedas contra EUR en **Bitstamp**. Cada semana **elige él mismo**
en qué monedas estar, entre 12 monedas grandes (BTC, ETH, LTC, XRP, SOL, ADA, LINK, DOT,
AVAX, DOGE, BCH y XLM), buscando la mejor subida con un riesgo moderado.
Funciona en **paper trading** (simulado con precios reales) y solo opera con dinero real
cuando lo enciendes tú con dos llaves (ver [`docs/claves-bitstamp.md`](docs/claves-bitstamp.md)).

> Aviso: ninguna estrategia garantiza beneficios. Puedes perder dinero. El bot prioriza
> limitar pérdidas (freno automático, límite mensual y tope de capital).

## Estrategia

**Rotación por momentum con selección de monedas** (detalles en [`bot/estrategia.py`](bot/estrategia.py)):

- Una vez por semana, con el cierre diario, mira las 12 monedas candidatas de [`config.yaml`](config.yaml).
- Solo considera las que están en tendencia alcista: por encima de su media de 50 días **y** con subida en los últimos 60 días.
- De esas, se queda con las **5 que más suben en relación con su riesgo** (subida dividida por volatilidad), repartiendo el capital a partes iguales entre los huecos (como mucho 1/5 en cada una). Como Bitstamp no acepta órdenes de menos de 10 €, reserva al menos 15 € por moneda: **con 55 € tiene como mucho 3, con un tercio en cada una**. Si hay menos en tendencia, el resto queda en euros.
- Si una moneda está muy volátil, compra menos de ella (volatilidad objetivo del 50% anual).
- Si en un mes el capital cae un 6%, vende todo y espera al mes siguiente.
- **Freno automático**: si el capital cae un 20% desde su máximo (con 55 €, por debajo de 44 €), vende todo y se queda en euros. Pasados al menos 30 días, vuelve solo cuando al menos la mitad de las monedas candidatas están en tendencia alcista.

Resultado en la prueba limpia (diciembre 2022 a noviembre 2026, comisiones y mínimo de 10 € de Bitstamp incluidos):
con **50 €** (mismas 3 monedas que con 55 €), **+34,8% anual con una caída máxima del -32%**, frente a +18,2% y -23% usando solo BTC, ETH y LTC.
Pero en el histórico completo desde 2018 gana menos (+17,9% frente a +21,0%) y cae más (-50% frente a -38%).
Estudio completo y **avisos importantes** en [`docs/informe-seleccion.md`](docs/informe-seleccion.md).

Lo que **no** hace: ganar todos los meses. Gana en pocas rachas fuertes (un tercio de los meses
en positivo) y en los mercados bajistas se queda en euros.

## Plan

1. ✅ Base del bot: configuración, conexión a Kraken y descarga de datos.
2. ✅ Estrategia y backtesting con 8 años de datos y validación fuera de muestra.
3. ✅ **Paper trading** diario con precios reales de Kraken, registro de operaciones y resumen mensual.
4. ✅ Bitstamp y selección automática de monedas.
5. **Dinero real** con poco capital (preparado, apagado hasta que lo enciendas).

## Uso

```bash
pip install -r requirements.txt
python -m bot precios                  # precio actual de cada moneda candidata
python -m bot descargar --dias 3000    # ~8 años de velas de 4h de Bitstamp en data/
python -m bot seleccion                # compara BTC/ETH/LTC con dejar elegir al bot
python -m bot backtest                 # prueba los parámetros de estrategia.json
python -m bot optimizar                # busca parámetros y escribe resultados/informe.md
python -m bot freno                    # estudia el freno automático y escribe resultados/informe-freno.md
python -m bot paper                    # un día de paper trading (estado en paper/)
python -m bot comprobar                # comprueba las claves del exchange (no opera)
python -m pytest -q                    # tests
```

Todo se ajusta en [`config.yaml`](config.yaml) (pares, capital y riesgo) y [`estrategia.json`](estrategia.json) (parámetros de la estrategia). Para un bot más prudente, baja `vol_objetivo` a 0.3: gana algo menos y cae menos.
Si cambias `capital_inicial`, el paper trading empieza de nuevo con ese capital y la simulación anterior se guarda en `anteriores/` dentro de la rama `paper`.

### Desde GitHub, sin instalar nada

- **Actions → Descargar datos → Run workflow**: guarda el histórico de Bitstamp en la rama `datos`.
- **Actions → Backtesting → Run workflow**: repite la optimización y publica el informe en el resumen de la ejecución.

## Paper trading

Cada día a las 00:15 UTC, GitHub Actions ejecuta `python -m bot paper`: descarga las velas
diarias de Bitstamp, decide y simula las órdenes al precio real con la comisión de Bitstamp.
El estado se guarda en la rama [`paper`](../../tree/paper) (`RESUMEN.md`, `operaciones.csv`, `diario.csv`).
Al cambiar de exchange, de monedas o de capital, la simulación empieza de nuevo y la anterior se guarda en `anteriores/`.

## Dinero real en Bitstamp

1. Crea la clave de API **sin permiso de retirada** y guárdala en GitHub como *secrets*
   `BITSTAMP_API_KEY` y `BITSTAMP_API_SECRET`: paso a paso en [`docs/claves-bitstamp.md`](docs/claves-bitstamp.md).
2. **Actions → Comprobar exchange → Run workflow**: comprueba la clave, enseña saldos y comisión,
   y hace un ensayo de las órdenes de hoy sin enviar ninguna.
3. Para encenderlo hacen falta **dos llaves a la vez**: `modo: real` en `config.yaml` **y** la
   variable del repositorio `BOT_DINERO_REAL=si`. Entonces **Actions → Dinero real** opera cada día
   a las 00:30 UTC y guarda su estado en la rama `real`. Para pararlo, borra la variable.

Aun así, el bot no opera si la clave puede retirar fondos. Empieza con como mucho
`real.capital_maximo` euros (55 ahora) y después solo usa sus propios euros: si pierde, no
rellena la pérdida con otros euros de la cuenta, así que el límite mensual y el freno la ven.

**Posiciones pequeñas.** Bitstamp no acepta órdenes de menos de 10 €. Si una venta dejaría un
resto de menos de 10 €, el bot vende todo. Si una moneda que hay que vender vale menos de 10 €,
compra 10 € más y vende todo junto, para que nunca quede atrapada. Restos de menos de 1 € se ignoran.

**Órdenes límite.** El bot pone órdenes límite *solo-maker* al mejor precio de su lado del libro,
que en Bitstamp pagan un **0,30%** en vez del **0,40%** de una orden a mercado (nivel inicial, nov-2026).
Cada orden se deja 1 minuto; si no se ha llenado, se cancela y se vuelve a poner, hasta 5 veces.
Lo que quede se ejecuta a mercado, para no quedarse a medias.

Kraken sigue disponible con `exchange: kraken` (claves en [`docs/claves-kraken.md`](docs/claves-kraken.md)).
