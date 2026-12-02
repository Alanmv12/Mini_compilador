"""Diagnosticos (errores) que producen el lexico y el sintactico."""

from dataclasses import dataclass


@dataclass
class Diagnostico:
    fase: str       # "lexico" | "sintactico"
    linea: int
    columna: int
    mensaje: str

    def __str__(self):
        return (f"[{self.fase}] linea {self.linea}, columna {self.columna}: "
                f"{self.mensaje}")
