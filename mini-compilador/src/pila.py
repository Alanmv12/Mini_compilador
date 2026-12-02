"""
Pila de objetos del analizador LR(1) (Practica 3).

La pila guarda objetos ElementoPila en lugar de enteros crudos:
    Terminal   -> simbolo terminal (identificador, '+', '$', ...)
    NoTerminal -> simbolo no terminal (<Expresion>, ...)
    Estado     -> estado del automata LR
"""

from abc import ABC, abstractmethod


class ElementoPila(ABC):
    @abstractmethod
    def muestra(self) -> str:
        """Representacion en texto del elemento."""


class Terminal(ElementoPila):
    def __init__(self, lexema: str, tipo: int):
        self.lexema = lexema
        self.tipo = tipo

    def muestra(self) -> str:
        return self.lexema


class NoTerminal(ElementoPila):
    def __init__(self, nombre: str, tipo: int):
        self.nombre = nombre
        self.tipo = tipo

    def muestra(self) -> str:
        return f"<{self.nombre}>"


class Estado(ElementoPila):
    def __init__(self, num_estado: int):
        self.num_estado = num_estado

    def muestra(self) -> str:
        return str(self.num_estado)


class Pila:
    def __init__(self):
        self._lista = []   # el tope es el ultimo elemento

    def push(self, elemento: ElementoPila):
        self._lista.append(elemento)

    def pop(self) -> ElementoPila:
        return self._lista.pop()

    def top(self) -> ElementoPila:
        return self._lista[-1]

    def vacia(self) -> bool:
        return not self._lista

    def muestra(self) -> str:
        return " ".join(e.muestra() for e in self._lista)
