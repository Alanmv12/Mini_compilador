"""
Tuberia completa del compilador:

    fuente --> lexico + sintactico (arbol) --> semantico --> generador de codigo

Cada etapa solo corre si la anterior no encontro errores que la hagan
inutil: sin arbol (error sintactico) no hay semantico, y solo se genera
codigo si el programa no tiene ningun error.
"""

from dataclasses import dataclass, field

from codegen import generar
from semantico import Semantico
from sintactico import analizar


@dataclass
class Compilacion:
    sintactico: object                        # Resultado del parser
    semantico: object = None                  # Semantico (None si se omitio)
    errores: list = field(default_factory=list)
    asm: str = None                           # ensamblador generado
    num_instrucciones: int = 0

    @property
    def ok(self):
        return not self.errores and self.asm is not None


def compilar(gramatica, fuente, traza=False):
    res = analizar(gramatica, fuente, traza=traza)
    c = Compilacion(sintactico=res, errores=list(res.errores))

    if res.sintaxis_ok:
        c.semantico = Semantico().analizar(res.arbol)
        c.errores += c.semantico.errores
        c.errores.sort(key=lambda e: (e.linea, e.columna))

    if res.sintaxis_ok and not c.errores:
        c.asm, c.num_instrucciones = generar(res.arbol)
    return c
