"""Módulo simulado de base de datos / saldos para ECO-Pay."""
import threading


class CuentaNoExisteError(Exception):
    """La cuenta indicada no existe en la base de datos."""


class SaldoInsuficienteError(Exception):
    """La cuenta de origen no tiene fondos suficientes."""


class BaseDatos:
    def __init__(self, saldos=None):
        self._saldos = dict(saldos or {})
        self._historial = []
        self._lock = threading.Lock()

    def crear_cuenta(self, cuenta, saldo_inicial=0.0):
        with self._lock:
            self._saldos[cuenta] = float(saldo_inicial)

    def existe(self, cuenta):
        return cuenta in self._saldos

    def obtener_saldo(self, cuenta):
        if cuenta not in self._saldos:
            raise CuentaNoExisteError(f"La cuenta '{cuenta}' no existe")
        return self._saldos[cuenta]

    def transferir(self, origen, destino, monto):
        """Mueve fondos de forma atómica (segura entre hilos)."""
        with self._lock:
            for c in (origen, destino):
                if c not in self._saldos:
                    raise CuentaNoExisteError(f"La cuenta '{c}' no existe")
            if self._saldos[origen] < monto:
                raise SaldoInsuficienteError(
                    f"Saldo insuficiente en '{origen}'")
            self._saldos[origen] -= monto
            self._saldos[destino] += monto
            self._historial.append((origen, destino, monto))

    @property
    def historial(self):
        return list(self._historial)
