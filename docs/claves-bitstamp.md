# Cómo crear las claves de API de Bitstamp

Las claves permiten que el bot vea tu saldo y, cuando tú lo decidas, compre y venda.
**Nunca deben poder retirar dinero.** Así, aunque alguien las robara, no podría sacar
fondos de tu cuenta. El bot lo comprueba y se niega a funcionar con una clave que pueda retirar.

## 1. Crear la clave en Bitstamp

1. Entra en [bitstamp.net](https://www.bitstamp.net) con tu cuenta, desde el navegador.
2. Pulsa tu perfil → **Settings** (Ajustes) → **API access** (Acceso API).
3. Pulsa **Create new API key** (Crear nueva clave).
4. Ponle un nombre, por ejemplo `bot-criptos`. Deja la restricción por IP **sin poner**
   (GitHub ejecuta el bot desde direcciones que cambian).
5. En los permisos marca **solo** los de consultar y operar (los nombres pueden variar un poco):
   - ✅ **Account balance** (saldo)
   - ✅ **User transactions** (movimientos)
   - ✅ **Open orders** y **Order status** (órdenes abiertas y estado)
   - ✅ **Cancel order** (cancelar órdenes)
   - ✅ **Buy/Sell limit order** y **Buy/Sell market order** (comprar y vender)
   - ✅ **Trading fees** (comisiones), si aparece
6. Deja **sin marcar** todo lo demás, y sobre todo cualquier permiso de retirada:
   - ❌ **Withdrawal** / **Crypto withdrawal** / **Bank withdrawal** (retiradas)
   - ❌ **Transfers** entre cuentas, **Deposit address** y similares
7. Confirma. Bitstamp te enseñará la **API key** (clave) y el **secret** (secreto).
   El secreto **solo se ve una vez**: cópialo en un sitio seguro hasta el paso 2.
8. Bitstamp manda un email para **activar** la clave. Pulsa el enlace o la clave no funcionará.

No mandes la clave ni el secreto por chat ni email, ni los pegues en ningún archivo del repositorio.

## 2. Guardarlas en GitHub (como *secrets*)

1. Abre el repositorio en GitHub → **Settings** → **Secrets and variables** → **Actions**.
2. **New repository secret**: nombre `BITSTAMP_API_KEY`, valor: la **API key**.
3. **New repository secret**: nombre `BITSTAMP_API_SECRET`, valor: el **secret**.

GitHub las guarda cifradas: nadie (ni tú) puede volver a verlas, solo usarlas el bot.

## 3. Comprobar que funciona

En GitHub: **Actions → Comprobar exchange → Run workflow**. En un minuto verás:

- Tus saldos en euros y en las monedas del bot.
- Tu comisión real en Bitstamp.
- "Bien: la clave no puede retirar fondos."
- Un **ensayo** de las órdenes que el bot haría hoy. **No se envía ninguna orden.**

Si sale "PELIGRO: esta clave PUEDE RETIRAR FONDOS", bórrala en Bitstamp y crea otra
siguiendo el paso 1.

## 4. Encender el dinero real (solo cuando tú lo decidas)

Hacen falta **dos llaves a la vez**:

1. `modo: real` en `config.yaml` (un cambio en el repositorio).
2. La variable del repositorio `BOT_DINERO_REAL` con valor `si`:
   **Settings → Secrets and variables → Actions → pestaña Variables → New repository variable**.

Con las dos, **Actions → Dinero real** opera cada día a las 00:30 UTC (01:30 en España en invierno).
Para **pararlo al momento**, borra la variable `BOT_DINERO_REAL` o cámbiala a `no`.
Si quieres además salir a euros, vende a mano en Bitstamp.

Protecciones que siguen activas en real:

- Nunca gestiona más de `real.capital_maximo` euros (200 por defecto), aunque la cuenta tenga más.
- Freno: si el capital cae un 20% desde su máximo (con 200 €, por debajo de 160 €), vende todo y
  se queda en euros al menos 30 días.
- Límite mensual: si el mes pierde un 6%, vende todo y espera al mes siguiente.

**Importante:** el bot cuenta como suyas todas las monedas candidatas que haya en la cuenta.
Si tienes otras criptos tuyas en Bitstamp que no quieres que toque, usa una subcuenta solo para el bot
o déjale en la cuenta únicamente los euros que quieras que gestione.
