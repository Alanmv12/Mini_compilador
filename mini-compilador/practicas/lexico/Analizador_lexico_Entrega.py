"""
Analizador Lexico
==================
Implementa el automata finito (AFD) visto en clase:

    Estado 0 (inicial)
        A-Z | a-z  -> Estado 1   (Identificador)
        0-9        -> Estado 100 (Entero)

    Estado 1 (Identificador, acepta)
        A-Z | a-z | 0-9 -> se queda en 1
        cualquier otro  -> termina token -> Id (o palabra reservada)

    Estado 100 (Entero, acepta)
        0-9 -> se queda en 100
        '.' -> Estado 2
        otro -> termina token -> Entero

    Estado 2 (despues del punto, todavia NO acepta)
        0-9 -> Estado 3
        otro -> error (numero real mal formado, ej. "23.")

    Estado 3 (Real, acepta)
        0-9 -> se queda en 3
        otro -> termina token -> Real
"""

PALABRAS_RESERVADAS = {"while", "switch", "if"}


def es_letra(ch):
    return ch.isalpha()


def es_digito(ch):
    return ch.isdigit()


def lex_sig(cadena, pos):
    """
    Obtiene el siguiente token a partir de la posicion 'pos'.
    Devuelve (lexema, tipo, nueva_pos).
    Si ya no hay mas caracteres, devuelve (None, None, pos).
    """
    n = len(cadena)

    # Saltar espacios en blanco antes de arrancar el AFD
    while pos < n and cadena[pos] in " \t\n":
        pos += 1

    if pos >= n:
        return None, None, pos

    edo = 0
    cad = ""
    continua = True

    while continua:
        ch = cadena[pos] if pos < n else None

        if edo == 0:
            if ch is not None and es_letra(ch):
                edo = 1
                cad += ch
                pos += 1
            elif ch is not None and es_digito(ch):
                edo = 100
                cad += ch
                pos += 1
            else:
                # simbolo que el AFD no reconoce (ej. '+', '@', etc.)
                return ch, "Desconocido", pos + 1

        elif edo == 1:  # Identificador
            if ch is not None and (es_letra(ch) or es_digito(ch)):
                cad += ch
                pos += 1
            else:
                continua = False

        elif edo == 100:  # Entero
            if ch is not None and es_digito(ch):
                cad += ch
                pos += 1
            elif ch == ".":
                edo = 2
                cad += ch
                pos += 1
            else:
                continua = False

        elif edo == 2:  # despues del punto, falta al menos un digito
            if ch is not None and es_digito(ch):
                edo = 3
                cad += ch
                pos += 1
            else:
                return cad, "Error", pos  # ej. "23." sin digitos despues

        elif edo == 3:  # Real
            if ch is not None and es_digito(ch):
                cad += ch
                pos += 1
            else:
                continua = False

    # El estado en que se quedo el AFD define el tipo de token
    if edo == 1:
        tipo = "PalabraReservada" if cad in PALABRAS_RESERVADAS else "Id"
    elif edo == 100:
        tipo = "Entero"
    elif edo == 3:
        tipo = "Real"
    else:
        tipo = "Error"

    return cad, tipo, pos


def analizar(cadena):
    """Recorre toda la cadena de entrada y regresa la lista de tokens."""
    tokens = []
    pos = 0
    while pos < len(cadena):
        cad, tipo, pos = lex_sig(cadena, pos)
        if cad is None:
            break
        tokens.append((cad, tipo))
    return tokens


if __name__ == "__main__":
    entrada = input("Cadena a analizar: ")
    print()
    for lexema, tipo in analizar(entrada):
        print(f"{lexema} - {tipo}")