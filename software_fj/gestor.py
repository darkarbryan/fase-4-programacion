"""Fachada ligera: listas en memoria y operaciones de alto nivel."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Optional

from software_fj.cliente import Cliente
from software_fj.excepciones import ErrorSoftwareFJ, ParametrosFaltantesError
from software_fj.logger_sistema import registrar_error, registrar_evento
from software_fj.reserva import Reserva
from software_fj.servicios import Servicio


class GestorSoftwareFJ:
    """Gestión en memoria de clientes, servicios y reservas (sin motor de BD)."""

    def __init__(self) -> None:
        self._clientes: list[Cliente] = []
        self._servicios: list[Servicio] = []
        self._reservas: list[Reserva] = []

    def registrar_cliente(self, cliente: Cliente) -> None:
        if any(c.identificador == cliente.identificador for c in self._clientes):
            raise ErrorSoftwareFJ(f"Cliente duplicado: {cliente.identificador}")
        self._clientes.append(cliente)
        registrar_evento(f"Gestor: cliente agregado a lista interna {cliente.identificador}.")

    def registrar_servicio(self, servicio: Servicio) -> None:
        if any(s.identificador == servicio.identificador for s in self._servicios):
            raise ErrorSoftwareFJ(f"Servicio duplicado: {servicio.identificador}")
        self._servicios.append(servicio)
        registrar_evento(f"Gestor: servicio agregado {servicio.identificador}.")

    def obtener_cliente(self, identificador: str) -> Optional[Cliente]:
        for c in self._clientes:
            if c.identificador == identificador:
                return c
        return None

    def obtener_servicio(self, codigo: str) -> Optional[Servicio]:
        for s in self._servicios:
            if s.identificador == codigo:
                return s
        return None

    def crear_reserva(
        self,
        codigo_reserva: str,
        id_cliente: str,
        codigo_servicio: str,
        duracion_horas: float,
        parametros_servicio: Optional[dict[str, Any]] = None,
    ) -> Reserva:
        if not codigo_reserva or not id_cliente or not codigo_servicio:
            raise ParametrosFaltantesError("codigo_reserva, id_cliente y codigo_servicio son obligatorios.")
        cliente = self.obtener_cliente(id_cliente)
        if cliente is None:
            raise ErrorSoftwareFJ(f"Cliente no encontrado: {id_cliente}")
        servicio = self.obtener_servicio(codigo_servicio)
        if servicio is None:
            raise ErrorSoftwareFJ(f"Servicio no encontrado: {codigo_servicio}")
        r = Reserva(codigo_reserva, cliente, servicio, duracion_horas, parametros_servicio)
        self._reservas.append(r)
        registrar_evento(f"Gestor: reserva creada en lista {codigo_reserva}.")
        return r

    def listar_resumen(self) -> str:
        return (
            f"Clientes: {len(self._clientes)}, "
            f"Servicios: {len(self._servicios)}, "
            f"Reservas: {len(self._reservas)}"
        )

    def manejar_operacion(self, etiqueta: str, operacion: Callable[[], None]) -> None:
        """Envoltorio de demostración: captura cualquier fallo y registra sin detener el programa."""
        try:
            operacion()
        except Exception as e:  # noqa: BLE001 — demo de estabilidad ante errores inesperados
            registrar_error(f"[{etiqueta}] Error no controlado en capa superior: {e}", exc_info=True)
        else:
            registrar_evento(f"[{etiqueta}] Operación finalizada sin excepción.")
        finally:
            registrar_evento(f"[{etiqueta}] Cierre de bloque operación.")
