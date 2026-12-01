"""Conexión con la cuenta del exchange (Bitstamp o Kraken) y modo real (desactivado por defecto).

El bot solo envía órdenes de verdad si se cumplen LAS DOS condiciones:
  1. `modo: real` en config.yaml.
  2. La variable de entorno BOT_DINERO_REAL vale exactamente "si".

En cualquier otro caso trabaja en *ensayo*: lee los saldos reales y calcula qué
compraría o vendería. En Kraken además manda las órdenes con `validate`, que hace
que Kraken las revise sin ejecutarlas; Bitstamp no tiene esa opción, así que en
ensayo no se le manda ninguna orden. No se mueve ni un euro.

Las órdenes son límite y solo-maker (en Bitstamp 0,30% en vez del 0,40% de una
orden a mercado; en Kraken 0,40% en vez de 0,80%); si no se llenan en unos
minutos, el resto se ejecuta a mercado.

Además, el bot se niega a operar si la clave de API tiene permiso de retirada
de fondos. Empieza con como mucho `real.capital_maximo` euros y después solo usa los
euros que son suyos (lo que tenía más lo que ha ganado o menos lo que ha perdido):
nunca toca otros euros que haya en la cuenta.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict
from datetime import date, datetime, timezone
from pathlib import Path

import ccxt

from .config import RAIZ, Config
from .estrategia import Parametros
from .paper import Estado, _anexar_csv, cierres_exchange, comprobar_pares, paso_diario

CARPETA = RAIZ / "real"
VARIABLE_ACTIVACION = "BOT_DINERO_REAL"


def _id(exchange) -> str:
    return getattr(exchange, "id", None) or "kraken"


def nombre(exchange) -> str:
    return _id(exchange).capitalize()


PARAMETROS_PROHIBIDOS = {"leverage", "margin", "marginMode", "reduceOnly", "positionSide", "trading_agreement"}


def solo_contado(exchange, par: str) -> None:
    """Sin apalancamiento: el bot solo compra y vende al contado (spot) con su propio dinero.

    Para si el mercado es de derivados (futuros, perpetuos, opciones). Nunca pide préstamos
    ni abre posiciones cortas: solo vende monedas que ya tiene.
    """
    mercado = exchange.market(par)
    tipo = mercado.get("type")
    if (tipo not in (None, "spot") or mercado.get("spot") is False
            or any(mercado.get(k) for k in ("contract", "swap", "future", "option"))):
        raise RuntimeError(f"{par} no es un mercado al contado ({tipo}): el bot no opera con apalancamiento")


def _orden(exchange, par, tipo, lado, cantidad, precio, params: dict):
    """Única puerta para crear órdenes: comprueba que es al contado y sin apalancamiento."""
    if PARAMETROS_PROHIBIDOS & set(params):
        raise RuntimeError(f"parámetros de apalancamiento no permitidos: {PARAMETROS_PROHIBIDOS & set(params)}")
    solo_contado(exchange, par)
    return exchange.create_order(par, tipo, lado, cantidad, precio, params)


def _solo_maker(exchange) -> dict:
    """Parámetro que hace que una orden límite solo pueda quedarse en el libro (maker).

    Si fuera a cruzarse con otra orden en el momento (y pagar comisión de taker), el
    exchange la rechaza o la cancela."""
    return {"moc_order": True} if _id(exchange) == "bitstamp" else {"postOnly": True}


def dinero_real_activado(cfg: Config, entorno: dict[str, str]) -> bool:
    return cfg.modo == "real" and entorno.get(VARIABLE_ACTIVACION, "").strip().lower() == "si"


ULTIMO_ERROR_RETIRADA = ""


def puede_retirar(exchange) -> bool | None:
    """True si la clave puede retirar fondos (peligroso), False si no, None si no se sabe.

    Kraken: consulta los métodos de retirada, que solo responde con permiso de retirada.
    Bitstamp: llama a la retirada de BTC SIN cantidad ni dirección. Con permiso de
    retirada, Bitstamp contesta que faltan esos datos; sin permiso, contesta
    "No permission found". En ningún caso se puede retirar nada, porque falta todo.
    """
    try:
        if _id(exchange) == "bitstamp":
            exchange.privatePostBtcWithdrawal({})
        else:
            exchange.privatePostWithdrawMethods({})
        return True
    except ccxt.PermissionDenied:
        return False
    except (ccxt.AuthenticationError, ccxt.NetworkError):
        return None
    except ccxt.BaseError as e:
        global ULTIMO_ERROR_RETIRADA
        ULTIMO_ERROR_RETIRADA = f"{type(e).__name__}: {str(e)[:300]}"
        # Bitstamp: "This field is required" => la clave SÍ tiene permiso de retirada
        return True if "required" in str(e).lower() else None


def saldos(exchange, pares: list[str]) -> tuple[float, dict[str, float]]:
    """Euros y unidades de cada moneda candidata del bot en la cuenta."""
    total = exchange.fetch_balance().get("total", {})
    efectivo = float(total.get("EUR") or 0.0)
    unidades = {par: float(total.get(par.split("/")[0]) or 0.0) for par in pares}
    return efectivo, unidades


def comprobar(cfg: Config, exchange) -> str:
    """Comprueba que las claves funcionan y que no pueden retirar fondos. No opera."""
    efectivo, unidades = saldos(exchange, cfg.pares)
    retirar = puede_retirar(exchange)
    l = [f"Conexión con {nombre(exchange)} correcta.", "", "Saldos en la cuenta:", f"  EUR: {efectivo:,.2f}"]
    l += [f"  {par.split('/')[0]}: {u:.8f}" for par, u in unidades.items() if u > 0]
    l += ["Solo contado (spot): el bot compra y vende con su propio dinero, sin apalancamiento.", ""]
    try:
        comision = exchange.fetch_trading_fee(cfg.pares[0])
        maker, taker = float(comision["maker"]), float(comision["taker"])
        if maker > 0.05 or taker > 0.05:   # algunos exchanges la dan ya en % (0.30 = 0,30%)
            maker, taker = maker / 100, taker / 100
        l += [f"Tu comisión en {cfg.pares[0]}: orden límite {maker:.2%}, a mercado {taker:.2%}", ""]
    except (ccxt.BaseError, AttributeError, KeyError, TypeError):
        pass
    if retirar is True:
        l.append(f"PELIGRO: esta clave PUEDE RETIRAR FONDOS. Bórrala en {nombre(exchange)} y crea otra sin ese permiso.")
    elif retirar is False:
        l.append("Bien: la clave no puede retirar fondos.")
    else:
        l.append("Aviso: no se ha podido comprobar el permiso de retirada.")
        if ULTIMO_ERROR_RETIRADA:
            l.append(f"  Respuesta del exchange: {ULTIMO_ERROR_RETIRADA}")
    return "\n".join(l)


def _cargar(carpeta: Path) -> Estado | None:
    ruta = carpeta / "estado.json"
    return Estado(**json.loads(ruta.read_text(encoding="utf-8"))) if ruta.exists() else None


def euros_del_bot(efectivo: float, valor_cripto: float, cfg: Config, guardados: float | None) -> float:
    """Euros de la cuenta que son del bot.

    El primer día, como mucho `real.capital_maximo` en total. Después, los euros que el
    bot tenía al terminar su última ejecución (`guardados`), ni uno más: si pierde, no
    rellena la pérdida con otros euros de la cuenta (el límite mensual y el freno no la
    verían), y si gana, sus ganancias siguen siendo suyas (recortarlas haría saltar el
    freno como si fueran una pérdida). Si la cuenta tiene menos euros, manda la cuenta.
    """
    tope = cfg.real.capital_maximo - valor_cripto if guardados is None else guardados
    return max(0.0, min(efectivo, tope))


def ordenes_del_dia(estado: Estado, cierres, precios: dict[str, float], hoy: date, p: Parametros,
                    cfg: Config, efectivo: float, unidades: dict[str, float],
                    guardados: float | None = None) -> list[dict]:
    """Aplica la misma lógica que el paper trading sobre los saldos reales.

    Solo se tienen en cuenta los euros del bot (ver `euros_del_bot`): si la cuenta tiene
    más, el resto no se toca.
    """
    valor_cripto = sum(u * precios[par] for par, u in unidades.items())
    estado.efectivo = euros_del_bot(efectivo, valor_cripto, cfg, guardados)
    estado.unidades = dict(unidades)
    ops = paso_diario(estado, cierres, precios, hoy, p, cfg)
    disponible = dict(unidades)
    for op in ops:
        cantidad = op["importe_eur"] / precios[op["par"]]
        if op["lado"] == "venta":
            cantidad = min(cantidad, disponible[op["par"]])
            disponible[op["par"]] -= cantidad
        else:
            disponible[op["par"]] += cantidad
        op["cantidad"] = cantidad
    return ops


INTENTOS_LIMITE = 5   # veces que se coloca la orden límite antes de pasar a mercado
ESPERA_SEGUNDOS = 60  # tiempo que se deja cada orden límite en el libro


def _precio_libro(exchange, par: str, lado: str) -> float:
    """Mejor precio del lado propio del libro: el de compra más alto o el de venta más bajo.

    Poner ahí la orden la deja esperando en el libro (maker), que paga menos comisión que
    una orden a mercado.
    """
    libro = exchange.fetch_order_book(par, 5)
    return float((libro["bids"] if lado == "buy" else libro["asks"])[0][0])


def _limite_con_plan_b(exchange, par: str, lado: str, cantidad: float, minimo: float,
                       dormir, intentos: int, espera: float) -> str:
    """Intenta llenar `cantidad` con órdenes límite solo-maker; lo que quede, a mercado."""
    pendiente, limite = cantidad, 0.0
    for _ in range(intentos):
        q = float(exchange.amount_to_precision(par, pendiente))
        if q <= 0 or q < minimo:
            break
        precio = float(exchange.price_to_precision(par, _precio_libro(exchange, par, lado)))
        try:
            orden = _orden(exchange, par, "limit", lado, q, precio, _solo_maker(exchange))
        except (ccxt.InsufficientFunds, ccxt.AuthenticationError, ccxt.PermissionDenied,
                ccxt.AccountSuspended):
            raise
        except ccxt.ExchangeError:
            continue  # el precio se movió y la orden habría cruzado: se vuelve a intentar
        dormir(espera)
        info = _estado_orden(exchange, orden["id"], par)
        if info.get("status") not in ("closed", "canceled", "expired", "rejected"):
            try:
                exchange.cancel_order(orden["id"], par)
            except ccxt.OrderNotFound:
                pass  # se llenó justo antes de cancelarla
            info = _estado_orden(exchange, orden["id"], par)
        lleno = _llenado(info, q)
        limite += lleno
        pendiente -= lleno
    texto = f"límite {limite:.8f}"
    q = float(exchange.amount_to_precision(par, max(pendiente, 0.0)))
    if q > 0 and q >= minimo:
        orden = _orden(exchange, par, "market", lado, q, None, {})
        texto += f", resto a mercado {q:.8f} ({orden.get('id')})"
    return texto


def _estado_orden(exchange, oid, par) -> dict:
    try:
        return exchange.fetch_order(oid, par)
    except ccxt.OrderNotFound:
        # Bitstamp no siempre encuentra una orden cancelada sin ejecutar nada
        return {"status": "canceled", "filled": 0.0}


def _llenado(info: dict, cantidad: float) -> float:
    """Cantidad ejecutada de una orden. Bitstamp la da como `amount_remaining` (lo que falta)."""
    restante = (info.get("info") or {}).get("amount_remaining")
    if restante is not None:
        return max(0.0, cantidad - float(restante))
    if info.get("filled") is not None:
        return float(info["filled"])
    return cantidad if info.get("status") == "closed" else 0.0


def enviar(exchange, ops: list[dict], real: bool, dormir=time.sleep,
           intentos: int = INTENTOS_LIMITE, espera: float = ESPERA_SEGUNDOS) -> list[dict]:
    """Manda las órdenes como límite (maker) en vez de a mercado, que cuesta más comisión.

    Cada orden se coloca al mejor precio de su lado del libro y se deja `espera` segundos;
    si no se ha llenado, se cancela y se vuelve a colocar al nuevo precio, hasta `intentos`
    veces. Lo que quede sin llenar se compra o vende a mercado, para que el bot nunca se
    quede a medias. Con real=False no se ejecuta nada: Kraken solo valida la orden límite
    y a Bitstamp no se le manda (no tiene modo de validar sin ejecutar).
    """
    exchange.load_markets()
    resultado = []
    for op in ops:
        mercado = exchange.market(op["par"])
        limites = mercado.get("limits", {}) or {}
        minimo = (limites.get("amount", {}) or {}).get("min") or 0.0
        minimo_eur = (limites.get("cost", {}) or {}).get("min") or 0.0
        cantidad = float(exchange.amount_to_precision(op["par"], op["cantidad"]))
        fila = {**op, "cantidad": cantidad, "real": real}
        lado = "sell" if op["lado"] == "venta" else "buy"
        if cantidad <= 0 or cantidad < minimo:
            fila["resultado"] = f"omitida: menor que el mínimo de {nombre(exchange)} ({minimo})"
        elif op["importe_eur"] < minimo_eur:
            fila["resultado"] = f"omitida: menos de {minimo_eur:g} EUR, el mínimo de {nombre(exchange)}"
        else:
            try:
                if real:
                    fila["resultado"] = "enviada: " + _limite_con_plan_b(
                        exchange, op["par"], lado, cantidad, minimo, dormir, intentos, espera)
                elif _id(exchange) == "kraken":
                    precio = float(exchange.price_to_precision(
                        op["par"], _precio_libro(exchange, op["par"], lado)))
                    _orden(exchange, op["par"], "limit", lado, cantidad, precio,
                                          {"postOnly": True, "validate": True})
                    fila["resultado"] = "orden límite validada por Kraken (no ejecutada)"
                else:
                    precio = _precio_libro(exchange, op["par"], lado)
                    fila["resultado"] = f"ensayo: se pondría límite a {precio:,.4f} (no enviada)"
            except ccxt.BaseError as e:
                fila["resultado"] = f"error: {e}"
        resultado.append(fila)
    return resultado


def ejecutar(cfg: Config, p: Parametros, exchange, entorno: dict[str, str],
             carpeta: Path = CARPETA) -> str:
    real = dinero_real_activado(cfg, entorno)
    if puede_retirar(exchange) is not False:
        raise SystemExit(f"La clave de {nombre(exchange)} puede retirar fondos (o no se ha podido comprobar). "
                         "El bot no opera con ella. Crea una clave solo con permisos de consulta y trading.")
    hoy = datetime.now(timezone.utc).date()
    comprobar_pares(exchange, cfg.pares)
    cierres = cierres_exchange(exchange, cfg.pares, dias=max(200, p.dias_minimos + 10))
    precios = {par: float(exchange.fetch_ticker(par)["last"]) for par in cfg.pares}
    efectivo, unidades = saldos(exchange, cfg.pares)

    estado = _cargar(carpeta) if real else None
    reinicio = estado is not None and estado.capital_maximo != cfg.real.capital_maximo
    if reinicio:
        estado = None   # cambió real.capital_maximo: se empieza de nuevo con el capital nuevo
    guardados = None
    if estado is None:
        estado = Estado.nuevo(cfg, hoy, precios)
        estado.capital_maximo = cfg.real.capital_maximo
        estado.capital_inicial = min(efectivo + sum(u * precios[par] for par, u in unidades.items()),
                                     cfg.real.capital_maximo)
        estado.maximo_fin_de_mes = estado.maximo_freno = estado.capital_inicial
    else:
        guardados = estado.efectivo   # euros del bot al terminar la última ejecución
    valor_cripto = sum(u * precios[par] for par, u in unidades.items())
    euros_ajenos = efectivo - euros_del_bot(efectivo, valor_cripto, cfg, guardados)
    ops = ordenes_del_dia(estado, cierres, precios, hoy, p, cfg, efectivo, unidades, guardados)
    hechas = enviar(exchange, ops, real)

    if real and hechas:
        # Lo que de verdad ha quedado tras las órdenes (comisiones reales, órdenes que fallaron).
        # Los euros que no son del bot no cambian al operar, así que el resto es del bot.
        despues, unidades_despues = saldos(exchange, cfg.pares)
        estado.efectivo = max(0.0, despues - euros_ajenos)
        estado.unidades = unidades_despues

    if real:  # en ensayo no se guarda nada
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "estado.json").write_text(json.dumps(asdict(estado), indent=2) + "\n", encoding="utf-8")
        _anexar_csv(carpeta / "operaciones.csv", hechas)

    l = [f"# {nombre(exchange)}: " + ("DINERO REAL" if real else "ensayo (no se ejecuta ninguna orden)"), "",
         f"Capital que gestiona el bot: {estado.capital(precios):,.2f} EUR "
         f"(empezó con como mucho {cfg.real.capital_maximo:,.2f} EUR)", ""]
    if reinicio:
        l += ["Ha cambiado real.capital_maximo: el bot empieza de nuevo con ese capital.", ""]
    if not hechas:
        l.append("Hoy no toca ninguna orden.")
    else:
        l += ["| Par | Lado | Cantidad | Importe | Resultado |", "|---|---|---|---|---|"]
        l += [f"| {h['par']} | {h['lado']} | {h['cantidad']:.8f} | {h['importe_eur']:,.2f} EUR | {h['resultado']} |"
              for h in hechas]
    l.append("")
    return "\n".join(l)
