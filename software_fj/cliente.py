"""Cliente con encapsulación y validaciones estrictas."""

from __future__ import annotations

import re
from software_fj.entidad import EntidadSistema
from software_fj.excepciones import ClienteInvalidoError, ParametrosFaltantesError
from software_fj.logger_sistema import registrar_evento


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Cliente(EntidadSistema):
    """Datos personales encapsulados; acceso controlado mediante propiedades."""

    def __init__(
        self,
        identificador: str,
        nombre_completo: str,
        correo: str,
        telefono: str,
        documento: str,
    ) -> None:
        super().__init__(identificador)
        self._nombre_completo = nombre_completo.strip()
        self._correo = correo.strip().lower()
        self._telefono = telefono.strip()
        self._documento = documento.strip()
        self._activo = True
        self.validar()
        registrar_evento(f"Cliente creado: {self.identificador}")

    @property
    def nombre_completo(self) -> str:
        return self._nombre_completo

    @property
    def correo(self) -> str:
        return self._correo

    @property
    def telefono(self) -> str:
        return self._telefono

    @property
    def documento(self) -> str:
        return self._documento

    @property
    def activo(self) -> bool:
        return self._activo

    def desactivar(self) -> None:
        self._activo = False
        registrar_evento(f"Cliente desactivado: {self.identificador}")

    def validar(self) -> None:
        if not self.identificador:
            raise ClienteInvalidoError("El identificador del cliente es obligatorio.")
        if not self._nombre_completo or len(self._nombre_completo) < 3:
            raise ClienteInvalidoError("Nombre completo demasiado corto o vacío.")
        if not _EMAIL_RE.match(self._correo):
            raise ClienteInvalidoError("Formato de correo electrónico inválido.")
        if not self._telefono.isdigit() or len(self._telefono) < 7:
            raise ClienteInvalidoError("Teléfono debe contener solo dígitos (mínimo 7).")
        if not self._documento.isalnum() or len(self._documento) < 5:
            raise ClienteInvalidoError("Documento alfanumérico inválido (mínimo 5).")

    @classmethod
    def desde_diccionario(cls, datos: dict) -> "Cliente":
        """Construcción con validación de claves obligatorias (try/except en el llamador)."""
        requeridos = ("identificador", "nombre_completo", "correo", "telefono", "documento")
        faltantes = [k for k in requeridos if k not in datos or datos[k] in (None, "")]
        if faltantes:
            raise ParametrosFaltantesError(f"Faltan campos obligatorios: {', '.join(faltantes)}")
        return cls(
            str(datos["identificador"]),
            str(datos["nombre_completo"]),
            str(datos["correo"]),
            str(datos["telefono"]),
            str(datos["documento"]),
        )

    def __str__(self) -> str:
        return f"{self.nombre_completo} <{self.correo}>"
