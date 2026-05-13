"""Servicio abstracto y especializaciones (polimorfismo y costos)."""

from __future__ import annotations

from abc import abstractmethod
from typing import Optional, overload

from software_fj.entidad import EntidadSistema
from software_fj.excepciones import (
    CalculoInconsistenteError,
    ParametrosServicioInvalidosError,
    ServicioNoDisponibleError,
)
from software_fj.logger_sistema import registrar_evento


class Servicio(EntidadSistema):
    """
    Servicio ofrecido por Software FJ.
    Sobrecarga documentada del cálculo de costo (impuestos / descuentos opcionales).
    """

    def __init__(self, codigo: str, nombre: str, tarifa_base_hora: float, disponible: bool = True):
        super().__init__(codigo)
        self._nombre = nombre.strip()
        self._tarifa_base_hora = float(tarifa_base_hora)
        self._disponible = disponible
        self._contexto_reserva: dict = {}
        if self._tarifa_base_hora <= 0:
            raise ParametrosServicioInvalidosError("La tarifa base por hora debe ser positiva.")
        self.validar()

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def tarifa_base_hora(self) -> float:
        return self._tarifa_base_hora

    @property
    def disponible(self) -> bool:
        return self._disponible

    def asegurar_disponibilidad(self) -> None:
        if not self._disponible:
            raise ServicioNoDisponibleError(f"Servicio {self.identificador} no disponible.")

    def preparar_contexto_reserva(self, **kwargs) -> None:
        """Parámetros puntuales (p. ej. unidades) usados solo durante el cálculo de una reserva."""
        self._contexto_reserva = dict(kwargs)

    def limpiar_contexto_reserva(self) -> None:
        self._contexto_reserva = {}

    @abstractmethod
    def validar_parametros_especificos(self, **kwargs) -> None:
        """Validación adicional por tipo de servicio."""

    @abstractmethod
    def describir(self) -> str:
        """Descripción orientada al cliente."""

    @abstractmethod
    def _costo_sin_extras(self, duracion_horas: float) -> float:
        """Costo antes de impuestos y descuentos."""

    def validar(self) -> None:
        if not self.identificador:
            raise ParametrosServicioInvalidosError("Código de servicio obligatorio.")
        if not self._nombre:
            raise ParametrosServicioInvalidosError("Nombre de servicio obligatorio.")

    @overload
    def calcular_costo(self, duracion_horas: float, /) -> float: ...

    @overload
    def calcular_costo(
        self,
        duracion_horas: float,
        /,
        *,
        impuesto_pct: float,
    ) -> float: ...

    @overload
    def calcular_costo(
        self,
        duracion_horas: float,
        /,
        *,
        descuento_pct: float,
    ) -> float: ...

    @overload
    def calcular_costo(
        self,
        duracion_horas: float,
        /,
        *,
        impuesto_pct: float,
        descuento_pct: float,
    ) -> float: ...

    def calcular_costo(
        self,
        duracion_horas: float,
        /,
        *,
        impuesto_pct: Optional[float] = None,
        descuento_pct: Optional[float] = None,
    ) -> float:
        """
        Variantes de costo: base, con IVA/impuesto, con descuento, o ambos.
        Orden lógico: subtotal → descuento → impuesto sobre el neto.
        """
        if duracion_horas <= 0:
            raise ParametrosServicioInvalidosError("La duración debe ser mayor que cero.")
        subtotal = self._costo_sin_extras(duracion_horas)
        if subtotal < 0:
            raise CalculoInconsistenteError("Subtotal negativo no permitido.")

        neto = subtotal
        if descuento_pct is not None:
            if not 0 <= descuento_pct <= 100:
                raise CalculoInconsistenteError("Descuento debe estar entre 0 y 100.")
            neto = subtotal * (1 - descuento_pct / 100.0)

        total = neto
        if impuesto_pct is not None:
            if impuesto_pct < 0:
                raise CalculoInconsistenteError("Impuesto no puede ser negativo.")
            total = neto * (1 + impuesto_pct / 100.0)

        redondeado = round(total, 2)
        if redondeado < 0:
            raise CalculoInconsistenteError("Total final inconsistente.")
        return redondeado


class ReservaSala(Servicio):
    """Reserva de salas de trabajo o reuniones."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        tarifa_base_hora: float,
        capacidad_maxima: int,
        disponible: bool = True,
    ):
        self._capacidad_maxima = int(capacidad_maxima)
        super().__init__(codigo, nombre, tarifa_base_hora, disponible)
        registrar_evento(f"Servicio sala registrado: {codigo}")

    def validar_parametros_especificos(self, **kwargs) -> None:
        personas = kwargs.get("personas")
        if personas is None:
            raise ParametrosServicioInvalidosError("Debe indicar número de personas para la sala.")
        if int(personas) > self._capacidad_maxima:
            raise ParametrosServicioInvalidosError(
                f"Capacidad excedida: máximo {self._capacidad_maxima} personas."
            )
        if int(personas) < 1:
            raise ParametrosServicioInvalidosError("Debe haber al menos una persona.")

    def describir(self) -> str:
        return (
            f"Sala '{self.nombre}' (código {self.identificador}), "
            f"hasta {self._capacidad_maxima} personas, "
            f"tarifa {self.tarifa_base_hora}/h."
        )

    def _costo_sin_extras(self, duracion_horas: float) -> float:
        return self.tarifa_base_hora * duracion_horas


class AlquilerEquipos(Servicio):
    """Alquiler de equipos (laptops, proyectores, etc.)."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        tarifa_base_hora: float,
        costo_logistica_fijo: float,
        disponible: bool = True,
    ):
        self._costo_logistica_fijo = float(costo_logistica_fijo)
        if self._costo_logistica_fijo < 0:
            raise ParametrosServicioInvalidosError("Costo logística no puede ser negativo.")
        super().__init__(codigo, nombre, tarifa_base_hora, disponible)
        registrar_evento(f"Servicio alquiler registrado: {codigo}")

    def validar_parametros_especificos(self, **kwargs) -> None:
        unidades = kwargs.get("unidades")
        if unidades is None:
            raise ParametrosServicioInvalidosError("Indique unidades a alquilar.")
        if int(unidades) < 1 or int(unidades) > 50:
            raise ParametrosServicioInvalidosError("Unidades debe estar entre 1 y 50.")

    def describir(self) -> str:
        return (
            f"Alquiler '{self.nombre}' ({self.identificador}): "
            f"{self.tarifa_base_hora}/h por unidad + logística {self._costo_logistica_fijo}."
        )

    def _costo_sin_extras(self, duracion_horas: float) -> float:
        unidades = int(self._contexto_reserva.get("unidades", 1))
        return self.tarifa_base_hora * duracion_horas * unidades + self._costo_logistica_fijo


class AsesoriaEspecializada(Servicio):
    """Asesorías técnicas con recargo por nivel de especialización."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        tarifa_base_hora: float,
        factor_especializacion: float,
        disponible: bool = True,
    ):
        self._factor = float(factor_especializacion)
        if self._factor < 1.0 or self._factor > 3.0:
            raise ParametrosServicioInvalidosError("Factor de especialización entre 1.0 y 3.0.")
        super().__init__(codigo, nombre, tarifa_base_hora, disponible)
        registrar_evento(f"Servicio asesoría registrado: {codigo}")

    def validar_parametros_especificos(self, **kwargs) -> None:
        tema = kwargs.get("tema")
        if not tema or len(str(tema).strip()) < 4:
            raise ParametrosServicioInvalidosError("Debe especificar un tema de asesoría válido.")

    def describir(self) -> str:
        return (
            f"Asesoría '{self.nombre}' ({self.identificador}), "
            f"factor especialización x{self._factor}, base {self.tarifa_base_hora}/h."
        )

    def _costo_sin_extras(self, duracion_horas: float) -> float:
        return self.tarifa_base_hora * duracion_horas * self._factor
