"""Entidad abstracta base para el modelo de dominio."""

from __future__ import annotations

from abc import ABC, abstractmethod


class EntidadSistema(ABC):
    """
    Representa entidades generales del sistema (identidad, validación uniforme).
    """

    def __init__(self, identificador: str) -> None:
        self._identificador = identificador.strip()

    @property
    def identificador(self) -> str:
        return self._identificador

    @abstractmethod
    def validar(self) -> None:
        """Lanza excepción de dominio si la entidad no es coherente."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.identificador!r})"
