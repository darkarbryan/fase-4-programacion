"""Reserva: integra cliente, servicio, duración y estado con manejo de excepciones."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, Any, Optional

from software_fj.excepciones import (
    ErrorSoftwareFJ,
    ReservaInvalidaError,
    ServicioNoDisponibleError,
)
from software_fj.logger_sistema import registrar_error, registrar_evento

if TYPE_CHECKING:
    from software_fj.cliente import Cliente
    from software_fj.servicios import Servicio


class EstadoReserva(str, Enum):
    PENDIENTE = "pendiente"
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    RECHAZADA = "rechazada"


class Reserva:
    """Ciclo de vida de una reserva con validaciones y transiciones controladas."""

    def __init__(
        self,
        codigo: str,
        cliente: "Cliente",
        servicio: "Servicio",
        duracion_horas: float,
        parametros_servicio: Optional[dict[str, Any]] = None,
    ):
        self._codigo = codigo.strip()
        self._cliente = cliente
        self._servicio = servicio
        self._duracion_horas = float(duracion_horas)
        self._estado = EstadoReserva.PENDIENTE
        self._parametros = parametros_servicio or {}
        self._monto_estimado: Optional[float] = None

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def estado(self) -> EstadoReserva:
        return self._estado

    @property
    def duracion_horas(self) -> float:
        return self._duracion_horas

    @property
    def monto_estimado(self) -> Optional[float]:
        return self._monto_estimado

    def procesar(self) -> float:
        """
        Valida cliente/servicio, calcula monto y deja la reserva lista para confirmación.
        Incluye try/except/else/finally y encadenamiento de excepciones.
        """
        costo: float = 0.0
        try:
            if not self._codigo:
                raise ReservaInvalidaError("Código de reserva vacío.")
            if not self._cliente.activo:
                raise ReservaInvalidaError("Cliente inactivo; no se procesa la reserva.")
            self._servicio.asegurar_disponibilidad()
            self._servicio.validar_parametros_especificos(**self._parametros)
            if self._duracion_horas <= 0 or self._duracion_horas > 24 * 14:
                raise ReservaInvalidaError("Duración fuera de rango permitido (0 < h ≤ 336).")

            self._servicio.preparar_contexto_reserva(**self._parametros)
            try:
                costo = self._servicio.calcular_costo(self._duracion_horas)
            finally:
                self._servicio.limpiar_contexto_reserva()

        except ReservaInvalidaError:
            self._estado = EstadoReserva.RECHAZADA
            registrar_error(f"Reserva {self._codigo} rechazada en procesamiento.", exc_info=True)
            raise
        except ErrorSoftwareFJ as exc:
            self._estado = EstadoReserva.RECHAZADA
            wrapped = ReservaInvalidaError(
                f"No se pudo procesar la reserva {self._codigo}: {exc}"
            )
            registrar_error(str(wrapped), exc_info=True)
            raise wrapped from exc
        else:
            self._monto_estimado = costo
            registrar_evento(
                f"Reserva {self._codigo} procesada; monto estimado {costo}; estado pendiente."
            )
            return costo
        finally:
            registrar_evento(f"Fin intento procesamiento reserva {self._codigo} (estado={self._estado}).")

    def confirmar(self) -> None:
        try:
            if self._estado != EstadoReserva.PENDIENTE:
                raise ReservaInvalidaError("Solo reservas pendientes pueden confirmarse.")
            if self._monto_estimado is None:
                raise ReservaInvalidaError("Debe procesarse la reserva antes de confirmar.")
        except ReservaInvalidaError as e:
            registrar_error(str(e))
            raise
        else:
            self._estado = EstadoReserva.CONFIRMADA
            registrar_evento(f"Reserva {self._codigo} confirmada.")
        finally:
            pass

    def cancelar(self, motivo: str = "") -> None:
        try:
            if self._estado == EstadoReserva.CANCELADA:
                raise ReservaInvalidaError("La reserva ya estaba cancelada.")
            if self._estado == EstadoReserva.RECHAZADA:
                raise ReservaInvalidaError("No se cancela una reserva ya rechazada.")
        except ReservaInvalidaError as e:
            registrar_error(str(e))
            raise
        else:
            self._estado = EstadoReserva.CANCELADA
            registrar_evento(f"Reserva {self._codigo} cancelada. Motivo: {motivo or 'N/D'}")
        finally:
            pass
