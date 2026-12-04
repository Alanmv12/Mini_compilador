"""
Pila de objetos del analizador LR(1) (Practica 3).

La pila guarda objetos ElementoPila en lugar de enteros crudos:
    Terminal   -> simbolo terminal (identificador, '+', '$', ...)
    NoTerminal -> simbolo no terminal (<Expresion>, ...)
    Estado     -> estado del automata LR

Para construir el arbol sintactico, cada Terminal y NoTerminal carga un
"valor": el Token (en un terminal) o el nodo del arbol ya construido (en
un no terminal). Al reducir, esos valores se juntan para armar el nodo
del lado izquierdo de la regla.
"""

from abc import ABC, abstractmethod


class ElementoPila(ABC):
    @abstractmethod
    def muestra(self) -> str:
        """Representacion en texto del elemento."""


class Terminal(ElementoPila):
    def __init__(self, lexema: str, tipo: int, valor=None):
        self.lexema = lexema
        self.tipo = tipo
        self.valor = valor      # el Token que se desplazo

    def muestra(self) -> str:
        return self.lexema


class NoTerminal(ElementoPila):
    def __init__(self, nombre: str, tipo: int, valor=None):
        self.nombre = nombre
        self.tipo = tipo
        self.valor = valor      # nodo del arbol construido al reducir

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

    def subtope(self) -> ElementoPila:
        """Elemento justo debajo del tope."""
        return self._lista[-2]

    def vacia(self) -> bool:
        return not self._lista

    def muestra(self) -> str:
        return " ".join(e.muestra() for e in self._lista)
