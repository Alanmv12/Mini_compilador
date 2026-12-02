"""
Analizador Lexico - Proyecto Taller de Compiladores
=====================================================
Reconoce:
    Identificador = letra (letra | digito)*
    Entero        = digito+
    Real          = entero . entero
    Cadena        = "..."                 (bonus, delimitada por comillas)
    Operadores:  + - * / = < > <= >= != == && || !
    Puntuacion:  ; , ( ) { }
    Palabras reservadas: if, while, return, else, int, float

--------------------------------------------------------------------
TABLA DE TIPOS (editable)
--------------------------------------------------------------------
Este es el UNICO lugar que hay que tocar si el profesor cambia los
codigos numericos durante el semestre. El resto del programa siempre
consulta esta tabla, nunca usa numeros "quemados" en el codigo.
"""

TABLA_TIPOS = {
    "identificador": 0,
    "entero": 1,
    "real": 2,
    "cadena": 3,
    "tipo": 4,      # int, float
    "opSuma": 5,    # +, -
    "opMul": 6,     # *, /
    "opRelac": 7,   # <, <=, >, >=
    "opOr": 8,      # ||
    "opAnd": 9,     # &&
    "opNot": 10,    # !
    "opIgualdad": 11,  # ==, !=
    ";": 12,
    ",": 13,
    "(": 14,
    ")": 15,
    "{": 16,
    "}": 17,
    "=": 18,
    "if": 19,
    "while": 20,
    "return": 21,
    "else": 22,
    "$": 23,        # marcador de fin de cadena
}

# Palabras reservadas -> a que ENTRADA de TABLA_TIPOS corresponden.
# "int" y "float" no tienen entrada propia: ambas son del tipo "tipo".
PALABRAS_RESERVADAS = {
    "if": "if",
    "while": "while",
    "return": "return",
    "else": "else",
    "int": "tipo",
    "float": "tipo",
}


def tipo_id(nombre_tipo):
    """Traduce el nombre de un tipo (ej. 'opSuma') a su numero segun TABLA_TIPOS."""
    return TABLA_TIPOS[nombre_tipo]


def es_letra(ch):
    return ch is not None and ch.isalpha()


def es_digito(ch):
    return ch is not None and ch.isdigit()


def lex_sig(cadena, pos):
    """
    Obtiene el siguiente token a partir de la posicion 'pos'.
    Devuelve (lexema, nombre_tipo, id_tipo, nueva_pos).
    Si ya no hay mas caracteres, devuelve (None, None, None, pos).
    """
    n = len(cadena)

    # Saltar espacios en blanco
    while pos < n and cadena[pos] in " \t\n\r":
        pos += 1

    if pos >= n:
        return None, None, None, pos

    ch = cadena[pos]
    sig = cadena[pos + 1] if pos + 1 < n else None

    # Identificador / palabra reservada 
    if es_letra(ch):
        edo = 1
        cad = ""
        while edo == 1:
            c = cadena[pos] if pos < n else None
            if es_letra(c) or es_digito(c):
                cad += c
                pos += 1
            else:
                edo = 0  # termina el token
        nombre = PALABRAS_RESERVADAS.get(cad, "identificador")
        return cad, nombre, tipo_id(nombre), pos

    # Entero / Real 
    if es_digito(ch):
        edo = 100
        cad = ""
        while edo == 100:
            c = cadena[pos] if pos < n else None
            if es_digito(c):
                cad += c
                pos += 1
            elif c == "." and es_digito(cadena[pos + 1] if pos + 1 < n else None):
                cad += c
                pos += 1
                edo = 3  # ya vimos digito+'.'+digito seguro -> real
            else:
                edo = 0
        if edo == 3:
            while pos < n and es_digito(cadena[pos]):
                cad += cadena[pos]
                pos += 1
            return cad, "real", tipo_id("real"), pos
        return cad, "entero", tipo_id("entero"), pos

    # Cadena (bonus, "...") 
    if ch == '"':
        cad = ch
        pos += 1
        while pos < n and cadena[pos] != '"':
            cad += cadena[pos]
            pos += 1
        if pos < n:  # cerro la comilla
            cad += cadena[pos]
            pos += 1
            return cad, "cadena", tipo_id("cadena"), pos
        return cad, "Error", None, pos  # cadena sin cerrar

    # Operadores de 2 caracteres (maximal munch) 
    dos = ch + sig if sig is not None else ""

    if dos == "<=" or dos == ">=":
        return dos, "opRelac", tipo_id("opRelac"), pos + 2
    if dos == "==" or dos == "!=":
        return dos, "opIgualdad", tipo_id("opIgualdad"), pos + 2
    if dos == "&&":
        return dos, "opAnd", tipo_id("opAnd"), pos + 2
    if dos == "||":
        return dos, "opOr", tipo_id("opOr"), pos + 2

    # Operadores / puntuacion de 1 caracter 
    if ch in "+-":
        return ch, "opSuma", tipo_id("opSuma"), pos + 1
    if ch in "*/":
        return ch, "opMul", tipo_id("opMul"), pos + 1
    if ch in "<>":
        return ch, "opRelac", tipo_id("opRelac"), pos + 1
    if ch == "!":
        return ch, "opNot", tipo_id("opNot"), pos + 1
    if ch == "=":
        return ch, "=", tipo_id("="), pos + 1
    if ch in ";,(){}":
        return ch, ch, tipo_id(ch), pos + 1

    # Simbolo no reconocido por la gramatica
    return ch, "Desconocido", None, pos + 1


def analizar(cadena):
    """
    Recorre toda la cadena de entrada y regresa la lista de tokens:
    [(lexema, nombre_tipo, id_tipo), ...]
    """
    tokens = []
    pos = 0
    while pos < len(cadena):
        lexema, nombre, idt, pos = lex_sig(cadena, pos)
        if lexema is None:
            break
        tokens.append((lexema, nombre, idt))
    return tokens


if __name__ == "__main__":
    entrada = input("Cadena a analizar: ")
    print()
    for lexema, nombre, idt in analizar(entrada):
        print(f"{lexema:<15}{nombre:<15}{idt}")