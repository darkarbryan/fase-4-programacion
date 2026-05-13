"""Excepciones personalizadas del dominio Software FJ."""


class ErrorSoftwareFJ(Exception):
    """Raíz de errores del sistema; permite capturar cualquier fallo de dominio."""

    pass


class ParametrosFaltantesError(ErrorSoftwareFJ):
    """Operación sin datos obligatorios."""

    pass


class ValidacionEntidadError(ErrorSoftwareFJ):
    """Datos inválidos al construir o actualizar una entidad."""

    pass


class ClienteInvalidoError(ValidacionEntidadError):
    """Cliente con identificación, contacto o datos personales inconsistentes."""

    pass


class ServicioNoDisponibleError(ErrorSoftwareFJ):
    """El servicio no está activo o no puede atender la solicitud."""

    pass


class ParametrosServicioInvalidosError(ValidacionEntidadError):
    """Parámetros específicos del servicio no cumplen reglas de negocio."""

    pass


class ReservaInvalidaError(ErrorSoftwareFJ):
    """Reserva incoherente o transición de estado no permitida."""

    pass


class CalculoInconsistenteError(ErrorSoftwareFJ):
    """Resultados numéricos fuera de rango o contradictorios."""

    pass
