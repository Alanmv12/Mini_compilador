"""
Definicion de tokens del lenguaje.

Aqui solo se dice QUE texto corresponde a QUE simbolo (por NOMBRE).
El numero de columna de cada simbolo NO esta aqui: se lee de
gramatica/compilador.inf. Asi, si el profesor cambia los IDs de los
tokens, solo hay que reemplazar los archivos .inf / .lr y el programa
sigue funcionando sin tocar el codigo.
"""

from dataclasses import dataclass

# Palabras que el lexico entrega como el simbolo "tipo"
TIPOS_RESERVADOS = {"int", "float", "void", "string", "bool"}

# Palabras reservadas cuyo simbolo se llama igual que la palabra
PALABRAS_RESERVADAS = {"if", "while", "return", "else"}

# Operadores de 2 caracteres (se prueban primero: "maximal munch")
OPERADORES_2 = {
    "==": "opIgualdad", "!=": "opIgualdad",
    "<=": "opRelac",    ">=": "opRelac",
    "&&": "opAnd",      "||": "opOr",
}

# Operadores y puntuacion de 1 caracter
OPERADORES_1 = {
    "+": "opSuma", "-": "opSuma",
    "*": "opMul",  "/": "opMul",
    "<": "opRelac", ">": "opRelac",
    "!": "opNot",
    ";": ";", ",": ",",
    "(": "(", ")": ")",
    "{": "{", "}": "}",
    "=": "=",
}

# Simbolos que el lexico necesita que existan en compilador.inf
SIMBOLOS_REQUERIDOS = (
    {"identificador", "entero", "real", "cadena", "tipo", "$"}
    | PALABRAS_RESERVADAS
    | set(OPERADORES_2.values())
    | set(OPERADORES_1.values())
)


@dataclass
class Token:
    lexema: str     # texto tal cual aparece en el codigo fuente
    simbolo: str    # nombre del simbolo terminal (ej. "opSuma")
    columna: int    # columna de la tabla LR (segun compilador.inf)
    linea: int      # posicion en el fuente (desde 1)
    col: int

    def __repr__(self):
        return f"<{self.simbolo} '{self.lexema}' {self.linea}:{self.col}>"
