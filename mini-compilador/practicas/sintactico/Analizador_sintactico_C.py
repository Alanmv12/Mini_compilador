# -*- coding: utf-8 -*-
"""
Analizador Sintactico LR(1) - version Python (pila de objetos)
Equivalente a la Practica 3 (analizadorLR1_objetos en C++), aplicado
a los Ejercicios 1 y 2 de la Practica de Analizador Sintactico LR(1).

Ejercicio 1:  E -> <id> + <id>
Ejercicio 2:  E -> <id> + E | <id>

Convencion de columnas de la tabla LR (igual que en la practica):
    id = 0      +  = 1      $ = 2      E = 3   (no terminal)
"""

from abc import ABC, abstractmethod



class ElementoPila(ABC):
    @abstractmethod
    def muestra(self) -> str:
        """Regresa la representacion en texto de este elemento."""
        raise NotImplementedError


class Terminal(ElementoPila):
    """Simbolo terminal metido a la pila (un identificador, '+', '$', ...)."""

    def __init__(self, lexema: str, tipo: int):
        self.lexema = lexema
        self.tipo = tipo

    def muestra(self) -> str:
        return self.lexema


class NoTerminal(ElementoPila):
    """Simbolo no terminal metido a la pila (ej. E)."""

    def __init__(self, nombre: str, tipo: int):
        self.nombre = nombre
        self.tipo = tipo

    def muestra(self) -> str:
        return self.nombre


class Estado(ElementoPila):
    """Estado del automata LR metido a la pila."""

    def __init__(self, num_estado: int):
        self.num_estado = num_estado

    def muestra(self) -> str:
        return str(self.num_estado)


# =========================================================================
# Pila, ahora aceptando objetos ElementoPila en lugar de enteros crudos
# =========================================================================
class Pila:
    def __init__(self):
        self._lista = []   # el tope de la pila es el ultimo elemento de la lista

    def push(self, elemento: ElementoPila):
        self._lista.append(elemento)

    def pop(self) -> ElementoPila:
        return self._lista.pop()

    def top(self) -> ElementoPila:
        return self._lista[-1]

    def vacia(self) -> bool:
        return len(self._lista) == 0

    def muestra(self) -> str:
        return "Pila: " + " ".join(e.muestra() for e in self._lista)


# =========================================================================
# Analizador Lexico (reconoce identificador, '+' y '$')
# =========================================================================
class Lexico:
    def __init__(self, entrada: str):
        self.entrada = entrada
        self.pos = 0
        self.simbolo = ""
        self.tipo = -1
        self._finalizado = False

    def terminado(self) -> bool:
        return self._finalizado

    def sig_simbolo(self):
        if self.pos >= len(self.entrada):
            self.simbolo = "$"
            self.tipo = 2
            self._finalizado = True
            return

        c = self.entrada[self.pos]

        if c == "+":
            self.simbolo = "+"
            self.tipo = 1
            self.pos += 1
            return

        if c.isalpha():
            lexema = ""
            while self.pos < len(self.entrada) and (
                self.entrada[self.pos].isalpha() or self.entrada[self.pos].isdigit()
            ):
                lexema += self.entrada[self.pos]
                self.pos += 1
            self.simbolo = lexema
            self.tipo = 0
            return

        # caracter no reconocido por esta gramatica: se ignora y se avanza
        self.pos += 1
        self.sig_simbolo()


# =========================================================================
# Algoritmo generico de analisis LR(1) usando la pila de objetos
# =========================================================================
def analizar_lr(tabla_lr, id_reglas, lon_reglas, produccion_por_regla,
                 cadena_entrada, nombre_ejercicio):

    print("=" * 65)
    print(f" {nombre_ejercicio}  ->  entrada: \"{cadena_entrada}\"")
    print("=" * 65)

    pila = Pila()
    lexico = Lexico(cadena_entrada)

    # Inicializacion: se mete el simbolo $ y el estado 0
    pila.push(Terminal("$", 2))
    pila.push(Estado(0))

    lexico.sig_simbolo()

    aceptacion = False
    error = False

    while not aceptacion and not error:
        estado_tope: Estado = pila.top()
        fila = estado_tope.num_estado
        columna = lexico.tipo
        accion = tabla_lr[fila][columna]

        print(pila.muestra())
        print(f"entrada: {lexico.simbolo}   (columna {columna})")
        print(f"fila: {fila}   accion: {accion}")

        if accion == 0:
            print(">> ERROR: no hay accion definida para este estado/simbolo.\n")
            error = True

        elif accion == -1:
            print(">> ACEPTACION\n")
            aceptacion = True

        elif accion < 0:
            # ---- Reduccion ----
            regla = -accion - 1
            longitud = lon_reglas[regla]
            produccion = produccion_por_regla[regla]
            print(f">> Reducir por regla {regla} ({produccion}): "
                  f"sacar {longitud} simbolo(s), {longitud * 2} elementos")

            for _ in range(longitud):
                pila.pop()   # se saca el estado
                pila.pop()   # se saca el simbolo (terminal o no terminal)

            nuevo_tope: Estado = pila.top()
            fila_goto = nuevo_tope.num_estado
            columna_goto = id_reglas[regla]        # columna del no terminal (E)
            accion_goto = tabla_lr[fila_goto][columna_goto]

            print(f">> Transicion (goto): fila {fila_goto}, "
                  f"columna {columna_goto} -> nuevo estado {accion_goto}\n")

            pila.push(NoTerminal("E", columna_goto))
            pila.push(Estado(accion_goto))
            # No se avanza el simbolo de entrada en una reduccion/goto

        else:
            # ---- Desplazamiento ----
            print(f">> Desplazar '{lexico.simbolo}', ir al estado {accion}\n")
            pila.push(Terminal(lexico.simbolo, lexico.tipo))
            pila.push(Estado(accion))
            lexico.sig_simbolo()

    if aceptacion:
        print(f'RESULTADO: la cadena "{cadena_entrada}" fue ACEPTADA.\n')
    else:
        print(f'RESULTADO: la cadena "{cadena_entrada}" fue RECHAZADA.\n')

    return aceptacion


# =========================================================================
# Ejercicio 1:  E -> id + id
# columnas: id=0, +=1, $=2, E=3
# =========================================================================
def ejercicio1():
    tabla_lr = {
        0: {0: 2, 1: 0, 2: 0, 3: 1},
        1: {0: 0, 1: 0, 2: -1, 3: 0},
        2: {0: 0, 1: 3, 2: 0, 3: 0},
        3: {0: 4, 1: 0, 2: 0, 3: 0},
        4: {0: 0, 1: 0, 2: -2, 3: 0},
    }
    id_reglas = {1: 3}       # regla1 reduce al no terminal E (columna 3)
    lon_reglas = {1: 3}      # 3 simbolos del lado derecho: id, +, id
    produccion = {1: "E -> id + id"}

    return analizar_lr(tabla_lr, id_reglas, lon_reglas, produccion,
                        "hola+mundo", "EJERCICIO 1 (E -> id + id)")


# =========================================================================
# Ejercicio 2:  E -> id + E | id
# columnas: id=0, +=1, $=2, E=3
# =========================================================================
def ejercicio2():
    tabla_lr = {
        0: {0: 2, 1: 0, 2: 0, 3: 1},
        1: {0: 0, 1: 0, 2: -1, 3: 0},
        2: {0: 0, 1: 3, 2: -3, 3: 0},
        3: {0: 2, 1: 0, 2: 0, 3: 4},
        4: {0: 0, 1: 0, 2: -2, 3: 0},
    }
    id_reglas = {1: 3, 2: 3}     # ambas reglas reducen a E (columna 3)
    lon_reglas = {1: 3, 2: 1}    # regla1: id,+,E (3) | regla2: id (1)
    produccion = {1: "E -> id + E", 2: "E -> id"}

    return analizar_lr(tabla_lr, id_reglas, lon_reglas, produccion,
                        "a+b+c+d+e+f", "EJERCICIO 2 (E -> id + E | id)")


if __name__ == "__main__":
    ejercicio1()
    ejercicio2()