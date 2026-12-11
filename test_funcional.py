"""Flujo de usuario: entrada de datos -> procesamiento -> respuesta formateada."""
from base_datos import BaseDatos
from eco_pay import procesar_pago


def formatear_respuesta(resp):
    return (f"[{resp['estado']}] Pago #{resp['id_transaccion']} de "
            f"${resp['monto']:.2f} desde {resp['origen']} hacia {resp['destino']}")


def flujo_usuario(entrada, bd):
    """Simula lo que haría la interfaz: parsea texto, procesa y responde."""
    try:
        monto = float(entrada["monto"])
        resp = procesar_pago(monto, entrada["origen"], entrada["destino"], bd=bd)
        return formatear_respuesta(resp)
    except ValueError as e:
        return f"[ERROR] {e}"
    except Exception as e:
        return f"[RECHAZADO] {e}"


def _bd():
    bd = BaseDatos()
    bd.crear_cuenta("ESTUDIANTE-01", 250.0)
    bd.crear_cuenta("BIBLIOTECA", 0.0)
    return bd


def test_flujo_completo_exitoso():
    bd = _bd()
    salida = flujo_usuario(
        {"monto": "25.5", "origen": "ESTUDIANTE-01", "destino": "BIBLIOTECA"}, bd)
    assert salida.startswith("[EXITOSO] Pago #")
    assert "$25.50" in salida and "BIBLIOTECA" in salida
    assert bd.obtener_saldo("BIBLIOTECA") == 25.5


def test_flujo_con_monto_invalido_muestra_error():
    salida = flujo_usuario(
        {"monto": "-10", "origen": "ESTUDIANTE-01", "destino": "BIBLIOTECA"}, _bd())
    assert salida == "[ERROR] El monto debe ser mayor a cero"


def test_flujo_con_saldo_insuficiente_es_rechazado():
    salida = flujo_usuario(
        {"monto": "9999", "origen": "ESTUDIANTE-01", "destino": "BIBLIOTECA"}, _bd())
    assert salida.startswith("[RECHAZADO]")
