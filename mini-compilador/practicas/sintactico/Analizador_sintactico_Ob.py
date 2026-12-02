"""
Pila de objetos - Analizador Sintáctico LR(1)
==============================================

La pila ahora utiliza objetos en lugar de enteros.

Clases:
    ElementoPila -> Clase base
    Terminal     -> Representa un símbolo terminal
    NoTerminal   -> Representa un símbolo no terminal
    Estado       -> Representa un estado del LR(1)
"""


class ElementoPila:
    """
    Clase base para los elementos que pueden estar
    dentro de la pila.
    """

    def muestra(self):
        pass


class Terminal(ElementoPila):
    """
    Representa un símbolo terminal de la gramática.
    """

    def __init__(self, simbolo):
        self.simbolo = simbolo

    def muestra(self):
        print(self.simbolo, end=" ")


class NoTerminal(ElementoPila):
    """
    Representa un símbolo no terminal de la gramática.
    """

    def __init__(self, simbolo):
        self.simbolo = simbolo

    def muestra(self):
        print(self.simbolo, end=" ")


class Estado(ElementoPila):
    """
    Representa un estado del Analizador Sintáctico LR(1).
    """

    def __init__(self, numero):
        self.numero = numero

    def muestra(self):
        print(self.numero, end=" ")


class Pila:
    """
    Pila que almacena objetos de tipo ElementoPila.
    """

    def __init__(self):
        self.lista = []

    def push(self, elemento):
        """
        Agrega un elemento a la pila.
        """
        self.lista.append(elemento)

    def pop(self):
        """
        Elimina y regresa el elemento que se encuentra
        en la parte superior de la pila.
        """
        if len(self.lista) == 0:
            return None

        return self.lista.pop()

    def top(self):
        """
        Regresa el elemento que se encuentra en la
        parte superior de la pila sin eliminarlo.
        """
        if len(self.lista) == 0:
            return None

        return self.lista[-1]

    def muestra(self):
        """
        Muestra todos los elementos de la pila.
        """

        print("Pila: ", end="")

        for elemento in self.lista:
            elemento.muestra()

        print()


def ejemplo():
    """
    Ejemplo de funcionamiento de la pila utilizando
    objetos.
    """

    pila = Pila()

    pila.push(Estado(0))
    pila.push(Terminal("id"))
    pila.push(Estado(1))
    pila.push(NoTerminal("E"))
    pila.push(Estado(2))

    pila.muestra()

    print("*********************************")

    pila.pop()

    pila.muestra()


if __name__ == "__main__":
    ejemplo()