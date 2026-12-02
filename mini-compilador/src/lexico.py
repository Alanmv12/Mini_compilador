"""
Analizador lexico.

Lee el codigo fuente caracter por caracter y entrega un token a la vez
(siguiente()), llevando la cuenta de linea y columna. Los errores lexicos
NO detienen el analisis: se anotan en self.errores y se sigue.

Reconoce:
    identificador = letra|_ (letra|digito|_)*
    entero        = digito+
    real          = digito+ . digito+
    cadena        = " ... "   (sin saltos de linea)
    operadores y puntuacion (ver tokens.py), palabras reservadas
    comentarios   // hasta fin de linea   y   /* ... */
"""

from errores import Diagnostico
from tokens import (Token, TIPOS_RESERVADOS, PALABRAS_RESERVADAS,
                    OPERADORES_1, OPERADORES_2)


class Lexico:
    def __init__(self, fuente, columnas):
        self.fuente = fuente
        self.columnas = columnas      # nombre de simbolo -> columna LR
        self.pos = 0
        self.linea = 1
        self.col = 1
        self.errores = []

    # ---------------------------------------------------------- utilidades
    def _car(self, desfase=0):
        i = self.pos + desfase
        return self.fuente[i] if i < len(self.fuente) else ""

    def _avanzar(self, n=1):
        for _ in range(n):
            if self.pos >= len(self.fuente):
                return
            if self.fuente[self.pos] == "\n":
                self.linea += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1

    def _error(self, linea, col, mensaje):
        self.errores.append(Diagnostico("lexico", linea, col, mensaje))

    def _token(self, lexema, simbolo, linea, col):
        return Token(lexema, simbolo, self.columnas[simbolo], linea, col)

    def _saltar_blancos_y_comentarios(self):
        while self.pos < len(self.fuente):
            c = self._car()
            if c.isspace():
                self._avanzar()
            elif c == "/" and self._car(1) == "/":
                while self._car() not in ("", "\n"):
                    self._avanzar()
            elif c == "/" and self._car(1) == "*":
                l, k = self.linea, self.col
                self._avanzar(2)
                while self.pos < len(self.fuente) and not (
                        self._car() == "*" and self._car(1) == "/"):
                    self._avanzar()
                if self.pos >= len(self.fuente):
                    self._error(l, k, "comentario '/*' sin cerrar")
                else:
                    self._avanzar(2)
            else:
                break

    # ------------------------------------------------------- reconocedores
    def _numero(self, l, k):
        f, j = self.fuente, self.pos
        while f[j:j + 1].isdigit():
            j += 1
        if f[j:j + 1] == ".":
            if f[j + 1:j + 2].isdigit():
                m = j + 1
                while f[m:m + 1].isdigit():
                    m += 1
                lexema = f[self.pos:m]
                self._avanzar(m - self.pos)
                return self._token(lexema, "real", l, k)
            # "23." -> real mal formado: se entrega el entero y se descarta el punto
            lexema = f[self.pos:j]
            self._error(l, k, f"real mal formado '{lexema}.': "
                              f"faltan digitos despues del punto")
            self._avanzar(j + 1 - self.pos)
            return self._token(lexema, "entero", l, k)
        lexema = f[self.pos:j]
        self._avanzar(j - self.pos)
        return self._token(lexema, "entero", l, k)

    def _cadena(self, l, k):
        f, j = self.fuente, self.pos + 1
        while j < len(f) and f[j] not in '"\n':
            j += 1
        if j < len(f) and f[j] == '"':
            lexema = f[self.pos:j + 1]
        else:
            lexema = f[self.pos:j]
            self._error(l, k, "cadena sin cerrar (falta '\"' antes del fin de linea)")
        self._avanzar(len(lexema))
        return self._token(lexema, "cadena", l, k)   # se entrega igual para no encadenar errores

    def _palabra(self, l, k):
        f, j = self.fuente, self.pos
        while j < len(f) and (f[j].isalnum() or f[j] == "_"):
            j += 1
        palabra = f[self.pos:j]
        self._avanzar(j - self.pos)
        if palabra in TIPOS_RESERVADOS:
            simbolo = "tipo"
        elif palabra in PALABRAS_RESERVADAS:
            simbolo = palabra
        else:
            simbolo = "identificador"
        return self._token(palabra, simbolo, l, k)

    # ------------------------------------------------------------ principal
    def siguiente(self):
        """Regresa el siguiente token; al terminar el archivo, el token '$'."""
        while True:
            self._saltar_blancos_y_comentarios()
            if self.pos >= len(self.fuente):
                return self._token("$", "$", self.linea, self.col)

            c = self._car()
            l, k = self.linea, self.col

            if c == '"':
                return self._cadena(l, k)
            if c.isdigit():
                return self._numero(l, k)
            if c.isalpha() or c == "_":
                return self._palabra(l, k)

            dos = c + self._car(1)
            if dos in OPERADORES_2:
                self._avanzar(2)
                return self._token(dos, OPERADORES_2[dos], l, k)
            if c in OPERADORES_1:
                self._avanzar()
                return self._token(c, OPERADORES_1[c], l, k)

            # caracter fuera del alfabeto: se reporta, se descarta y se sigue
            self._error(l, k, f"caracter no reconocido '{c}'")
            self._avanzar()


def tokenizar(fuente, columnas):
    """Solo lexico: regresa (lista_de_tokens_sin_$, errores)."""
    lex = Lexico(fuente, columnas)
    tokens = []
    while True:
        t = lex.siguiente()
        if t.simbolo == "$":
            break
        tokens.append(t)
    return tokens, lex.errores
