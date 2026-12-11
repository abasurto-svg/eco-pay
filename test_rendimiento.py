"""Carga: 500 transacciones continuas (secuencial) y concurrentes (threading)."""
import threading
import time
from base_datos import BaseDatos
from eco_pay import procesar_pago

N = 500


def _bd():
    bd = BaseDatos()
    bd.crear_cuenta("ORIGEN", 1_000_000.0)
    bd.crear_cuenta("DESTINO", 0.0)
    return bd


def ejecutar_secuencial(n=N):
    bd, tiempos = _bd(), []
    inicio = time.perf_counter()
    for _ in range(n):
        t0 = time.perf_counter()
        procesar_pago(10, "ORIGEN", "DESTINO", bd=bd)
        tiempos.append(time.perf_counter() - t0)
    total = time.perf_counter() - inicio
    return bd, tiempos, total


def ejecutar_concurrente(n=N, hilos=10):
    bd, tiempos, lock = _bd(), [], threading.Lock()

    def trabajador(cantidad):
        for _ in range(cantidad):
            t0 = time.perf_counter()
            procesar_pago(10, "ORIGEN", "DESTINO", bd=bd)
            dt = time.perf_counter() - t0
            with lock:
                tiempos.append(dt)

    inicio = time.perf_counter()
    lista = [threading.Thread(target=trabajador, args=(n // hilos,)) for _ in range(hilos)]
    for h in lista: h.start()
    for h in lista: h.join()
    total = time.perf_counter() - inicio
    return bd, tiempos, total


def test_500_transacciones_secuenciales():
    bd, tiempos, total = ejecutar_secuencial()
    promedio = sum(tiempos) / len(tiempos)
    print(f"\n[SECUENCIAL] {len(tiempos)} tx | total {total:.4f}s | "
          f"promedio {promedio*1000:.4f} ms/op | {len(tiempos)/total:.0f} tx/s")
    assert len(tiempos) == N
    assert bd.obtener_saldo("DESTINO") == N * 10
    assert promedio < 0.01  # umbral: < 10 ms por operación


def test_500_transacciones_concurrentes():
    bd, tiempos, total = ejecutar_concurrente()
    promedio = sum(tiempos) / len(tiempos)
    print(f"\n[CONCURRENTE] {len(tiempos)} tx | total {total:.4f}s | "
          f"promedio {promedio*1000:.4f} ms/op | {len(tiempos)/total:.0f} tx/s")
    assert len(tiempos) == N
    # integridad: ninguna transacción se perdió ni se duplicó
    assert bd.obtener_saldo("DESTINO") == N * 10
    assert bd.obtener_saldo("ORIGEN") + bd.obtener_saldo("DESTINO") == 1_000_000.0
    assert promedio < 0.01
