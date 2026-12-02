"""
Analizador Lexico - Modulo 1
Reconoce dos tipos de token:

    identificador = letra (letra | digito)*
    real          = entero . entero+          (entero = digito+)

Implementado como automata finito de estados, leyendo caracter por
caracter (mismo enfoque que el ejemplo de referencia en C++).
"""

# ---------------------------------------------------------------------------
# Tipos de token (facil de editar/ampliar cuando cambien los IDs del curso)
# ---------------------------------------------------------------------------
ID_IDENTIFICADOR = 0
ID_REAL = 1
ID_ERROR = -1

NOMBRES_TOKEN = {
    ID_IDENTIFICADOR: "identificador",
    ID_REAL: "real",
    ID_ERROR: "error",
}

# Estados del automata
Q0 = 0   # estado inicial
Q_ID = 1        # dentro de un identificador
Q_ENTERO = 2    # leyendo la parte entera de un numero
Q_PUNTO = 3     # se acaba de leer el punto decimal (aun sin digitos despues)
Q_REAL = 4      # dentro de la parte decimal (ya es real valido)
Q_FINAL = 5     # estado de aceptacion generico (se resuelve por tipo)
Q_ERROR = -1


def es_letra(c):
    return c.isalpha() or c == "_"


def es_digito(c):
    return c.isdigit()


class Token:
    def __init__(self, lexema, tipo, linea):
        self.lexema = lexema
        self.tipo = tipo
        self.linea = linea

    def __repr__(self):
        return f"<{NOMBRES_TOKEN.get(self.tipo, '??')}, '{self.lexema}', linea {self.linea}>"


class AnalizadorLexico:
    def __init__(self, codigo_fuente):
        self.codigo = codigo_fuente
        self.pos = 0
        self.linea = 1
        self.n = len(codigo_fuente)
        self.tokens = []
        self.errores = []

    def _actual(self):
        if self.pos < self.n:
            return self.codigo[self.pos]
        return None

    def _avanzar(self):
        c = self._actual()
        if c == "\n":
            self.linea += 1
        self.pos += 1

    def _saltar_espacios(self):
        while self._actual() is not None and self._actual() in " \t\r\n":
            self._avanzar()

    def siguiente_token(self):
        """Obtiene el siguiente token aplicando el automata."""
        self._saltar_espacios()
        c = self._actual()
        if c is None:
            return None  # fin de archivo

        lexema = ""
        estado = Q0
        linea_inicio = self.linea

        while True:
            c = self._actual()

            if estado == Q0:
                if c is not None and es_letra(c):
                    lexema += c
                    self._avanzar()
                    estado = Q_ID
                elif c is not None and es_digito(c):
                    lexema += c
                    self._avanzar()
                    estado = Q_ENTERO
                else:
                    # caracter no reconocido por esta gramatica -> se reporta y se descarta
                    self.errores.append(
                        f"Linea {self.linea}: caracter no reconocido '{c}'"
                    )
                    self._avanzar()
                    return self.siguiente_token()

            elif estado == Q_ID:
                if c is not None and (es_letra(c) or es_digito(c)):
                    lexema += c
                    self._avanzar()
                else:
                    return Token(lexema, ID_IDENTIFICADOR, linea_inicio)

            elif estado == Q_ENTERO:
                if c is not None and es_digito(c):
                    lexema += c
                    self._avanzar()
                elif c == ".":
                    lexema += c
                    self._avanzar()
                    estado = Q_PUNTO
                else:
                    # entero "suelto": no forma parte de la gramatica pedida
                    # (solo identificador y real), se marca como error de lexico
                    self.errores.append(
                        f"Linea {linea_inicio}: '{lexema}' es un entero, "
                        f"no un real valido (falta '.parte_decimal')"
                    )
                    return Token(lexema, ID_ERROR, linea_inicio)

            elif estado == Q_PUNTO:
                if c is not None and es_digito(c):
                    lexema += c
                    self._avanzar()
                    estado = Q_REAL
                else:
                    self.errores.append(
                        f"Linea {linea_inicio}: '{lexema}' invalido, "
                        f"se esperaba al menos un digito despues del punto"
                    )
                    return Token(lexema, ID_ERROR, linea_inicio)

            elif estado == Q_REAL:
                if c is not None and es_digito(c):
                    lexema += c
                    self._avanzar()
                else:
                    return Token(lexema, ID_REAL, linea_inicio)

    def analizar(self):
        self.tokens = []
        while True:
            tok = self.siguiente_token()
            if tok is None:
                break
            self.tokens.append(tok)
        return self.tokens


def main():
    codigo = """
    contador 3.14
    x1 total2 _aux
    12.5 007.100 3.
    numero3letras variable_con_guion
    """

    analizador = AnalizadorLexico(codigo)
    tokens = analizador.analizar()

    print("=== TOKENS RECONOCIDOS ===")
    for t in tokens:
        print(t)

    if analizador.errores:
        print("\n=== ERRORES LEXICOS ===")
        for e in analizador.errores:
            print(e)


if __name__ == "__main__":
    main()