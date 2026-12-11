import pytest
from eco_pay import procesar_pago, sanitizar_cuenta


def test_pago_exitoso():
    r = procesar_pago(100.50, "CTA-001", "CTA-002")
    assert r["estado"] == "EXITOSO"
    assert r["monto"] == 100.50
    assert r["origen"] == "CTA-001" and r["destino"] == "CTA-002"
    assert len(r["id_transaccion"]) == 12


def test_ids_de_transaccion_son_unicos():
    ids = {procesar_pago(1, "AAA", "BBB")["id_transaccion"] for _ in range(50)}
    assert len(ids) == 50


@pytest.mark.parametrize("monto", [0, -1, -100.5])
def test_monto_no_positivo_lanza_valueerror(monto):
    with pytest.raises(ValueError):
        procesar_pago(monto, "CTA-001", "CTA-002")


@pytest.mark.parametrize("monto", ["100", None, True, [10], float("nan")])
def test_monto_invalido_lanza_valueerror(monto):
    with pytest.raises(ValueError):
        procesar_pago(monto, "CTA-001", "CTA-002")


@pytest.mark.parametrize("origen,destino", [
    ("", "CTA-002"), ("CTA-001", ""), ("   ", "CTA-002"),
    (None, "CTA-002"), ("CTA-001", None),
])
def test_cuentas_vacias_lanzan_valueerror(origen, destino):
    with pytest.raises(ValueError):
        procesar_pago(10, origen, destino)


def test_cuentas_iguales_lanzan_valueerror():
    with pytest.raises(ValueError):
        procesar_pago(10, "CTA-001", "CTA-001")


def test_sanitizar_cuenta_limpia_espacios():
    assert sanitizar_cuenta("  CTA-001 ") == "CTA-001"
