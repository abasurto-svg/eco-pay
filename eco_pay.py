"""ECO-Pay: módulo de transacciones de la plataforma de servicios universitarios."""
import re
import uuid

# Solo letras, números, guion y guion bajo (previene inyecciones)
_PATRON_CUENTA = re.compile(r"^[A-Za-z0-9_-]{3,30}$")


def sanitizar_cuenta(cuenta, nombre="cuenta"):
    """Valida que la cuenta sea un texto no vacío y sin caracteres peligrosos."""
    if not isinstance(cuenta, str) or not cuenta.strip():
        raise ValueError(f"La {nombre} no puede estar vacía")
    cuenta = cuenta.strip()
    if not _PATRON_CUENTA.match(cuenta):
        raise ValueError(f"La {nombre} contiene caracteres no permitidos")
    return cuenta


def procesar_pago(monto, cuenta_origen, cuenta_destino, bd=None):
    """Procesa un pago.

    Valida monto positivo y cuentas no vacías. Si se entrega una base de datos
    (`bd`), ejecuta la transferencia de saldo.

    Lanza ValueError si los datos son inválidos.
    """
    if isinstance(monto, bool) or not isinstance(monto, (int, float)):
        raise ValueError("El monto debe ser numérico")
    if monto != monto or monto <= 0:  # NaN o <= 0
        raise ValueError("El monto debe ser mayor a cero")

    origen = sanitizar_cuenta(cuenta_origen, "cuenta de origen")
    destino = sanitizar_cuenta(cuenta_destino, "cuenta de destino")
    if origen == destino:
        raise ValueError("La cuenta de origen y destino no pueden ser iguales")

    if bd is not None:
        bd.transferir(origen, destino, monto)

    return {
        "estado": "EXITOSO",
        "id_transaccion": uuid.uuid4().hex[:12],
        "monto": round(float(monto), 2),
        "origen": origen,
        "destino": destino,
    }
