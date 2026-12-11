import pytest
from eco_pay import procesar_pago

PAYLOADS = [
    "' OR '1'='1",
    "CTA-001'; DROP TABLE cuentas;--",
    "<script>alert('xss')</script>",
    "../../etc/passwd",
    "$(rm -rf /)",
    "CTA-001\nCTA-002",
    "CTA 001",
    "A" * 500,
    "{{7*7}}",
    "cuenta\x00nula",
]


@pytest.mark.parametrize("payload", PAYLOADS)
def test_cuenta_origen_rechaza_payloads(payload):
    with pytest.raises(ValueError):
        procesar_pago(10, payload, "CTA-002")


@pytest.mark.parametrize("payload", PAYLOADS)
def test_cuenta_destino_rechaza_payloads(payload):
    with pytest.raises(ValueError):
        procesar_pago(10, "CTA-001", payload)


@pytest.mark.parametrize("monto", ["10; DROP TABLE x", "1e999999999", "<b>5</b>", {"$gt": 0}])
def test_monto_rechaza_tipos_no_numericos(monto):
    with pytest.raises(ValueError):
        procesar_pago(monto, "CTA-001", "CTA-002")
