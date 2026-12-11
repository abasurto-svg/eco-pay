import pytest
from base_datos import BaseDatos, CuentaNoExisteError, SaldoInsuficienteError
from eco_pay import procesar_pago


@pytest.fixture
def bd():
    base = BaseDatos()
    base.crear_cuenta("CTA-001", 500.0)
    base.crear_cuenta("CTA-002", 100.0)
    return base


def test_flujo_pago_actualiza_saldos(bd):
    r = procesar_pago(200, "CTA-001", "CTA-002", bd=bd)
    assert r["estado"] == "EXITOSO"
    assert bd.obtener_saldo("CTA-001") == 300.0
    assert bd.obtener_saldo("CTA-002") == 300.0
    assert bd.historial == [("CTA-001", "CTA-002", 200)]


def test_saldo_insuficiente_no_modifica_saldos(bd):
    with pytest.raises(SaldoInsuficienteError):
        procesar_pago(1000, "CTA-001", "CTA-002", bd=bd)
    assert bd.obtener_saldo("CTA-001") == 500.0
    assert bd.obtener_saldo("CTA-002") == 100.0
    assert bd.historial == []


def test_cuenta_inexistente(bd):
    with pytest.raises(CuentaNoExisteError):
        procesar_pago(10, "CTA-001", "NO-EXISTE", bd=bd)


def test_pago_invalido_no_toca_la_base(bd):
    with pytest.raises(ValueError):
        procesar_pago(-5, "CTA-001", "CTA-002", bd=bd)
    assert bd.obtener_saldo("CTA-001") == 500.0


def test_pagos_consecutivos_conservan_el_total(bd):
    total_antes = bd.obtener_saldo("CTA-001") + bd.obtener_saldo("CTA-002")
    for _ in range(5):
        procesar_pago(50, "CTA-001", "CTA-002", bd=bd)
    total_despues = bd.obtener_saldo("CTA-001") + bd.obtener_saldo("CTA-002")
    assert total_antes == total_despues
    assert bd.obtener_saldo("CTA-001") == 250.0
