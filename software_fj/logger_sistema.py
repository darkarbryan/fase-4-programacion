"""Registro centralizado de eventos y errores en archivo (sin base de datos)."""

from __future__ import annotations

import logging
from pathlib import Path


_LOGGERS: dict[str, logging.Logger] = {}


def _directorio_logs() -> Path:
    base = Path(__file__).resolve().parent.parent
    carpeta = base / "logs"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def obtener_logger(nombre: str = "software_fj") -> logging.Logger:
    """Configura y devuelve un logger que escribe en `logs/software_fj.log`."""
    if nombre in _LOGGERS:
        return _LOGGERS[nombre]

    logger = logging.getLogger(nombre)
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()
    logger.propagate = False

    ruta = _directorio_logs() / f"{nombre}.log"
    fh = logging.FileHandler(ruta, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    _LOGGERS[nombre] = logger
    return logger


def registrar_evento(mensaje: str, nivel: int = logging.INFO) -> None:
    """Evento de negocio relevante (no necesariamente error)."""
    obtener_logger().log(nivel, mensaje)


def registrar_error(mensaje: str, exc_info: bool = False) -> None:
    """Errores detectados; mantiene trazabilidad con opción de stack trace."""
    obtener_logger().error(mensaje, exc_info=exc_info)
