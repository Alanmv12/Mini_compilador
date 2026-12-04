"""
Arbol sintactico (AST).

Cada vez que el parser LR(1) reduce una regla de la gramatica se llama a
construir(numero_de_regla, hijos). 'hijos' trae, en orden, el valor de cada
simbolo del lado derecho de la regla: un Token si era un terminal, o el nodo
ya construido si era un no terminal. La funcion regresa el valor del no
terminal del lado izquierdo.

Las reglas son las de gramatica/compilador.inf (R1 ... R52).
"""

from dataclasses import dataclass
from typing import Any, List, Optional

from tokens import Token

nodo = dataclass(eq=False)   # eq=False: los nodos se comparan por identidad


# ----------------------------------------------------------------- nodos
@nodo
class Programa:
    definiciones: List[Any]


@nodo
class DefVar:
    tipo: str
    nombres: List[Token]                # identificadores declarados
    simbolos: Optional[list] = None     # los llena el semantico


@nodo
class Param:
    tipo: str
    nombre: Token
    simbolo: Any = None


@nodo
class DefFunc:
    tipo: str
    nombre: Token
    params: List[Param]
    cuerpo: List[Any]                   # DefVar y sentencias, en orden
    simbolo: Any = None
    nlocales: int = 0                   # parametros + variables locales


@nodo
class Asignacion:
    nombre: Token
    expr: Any
    simbolo: Any = None


@nodo
class If:
    cond: Any
    entonces: List[Any]
    sino: Optional[List[Any]]
    token: Token


@nodo
class While:
    cond: Any
    cuerpo: List[Any]
    token: Token


@nodo
class Return:
    expr: Optional[Any]
    token: Token


@nodo
class Llamada:                          # sirve como sentencia y como expresion
    nombre: Token
    args: List[Any]
    tipo: Optional[str] = None
    simbolo: Any = None


@nodo
class Var:
    token: Token
    tipo: Optional[str] = None
    simbolo: Any = None


@nodo
class Literal:
    token: Token
    tipo: str                           # "int" | "float" | "string"


@nodo
class BinOp:
    op: Token
    izq: Any
    der: Any
    tipo: Optional[str] = None


@nodo
class UnOp:
    op: Token
    expr: Any
    tipo: Optional[str] = None


# ------------------------------------------------- acciones por regla
# h = lista con el valor de cada simbolo del lado derecho de la regla
ACCIONES = {
    1:  lambda h: Programa(h[0]),                           # programa ::= Definiciones
    2:  lambda h: [],                                       # Definiciones ::= \e
    3:  lambda h: [h[0]] + h[1],                            # Definiciones ::= Definicion Definiciones
    4:  lambda h: h[0],                                     # Definicion ::= DefVar
    5:  lambda h: h[0],                                     # Definicion ::= DefFunc
    6:  lambda h: DefVar(h[0].lexema, [h[1]] + h[2]),       # DefVar ::= tipo id ListaVar ;
    7:  lambda h: [],                                       # ListaVar ::= \e
    8:  lambda h: [h[1]] + h[2],                            # ListaVar ::= , id ListaVar
    9:  lambda h: DefFunc(h[0].lexema, h[1], h[3], h[5]),   # DefFunc ::= tipo id ( Parametros ) BloqFunc
    10: lambda h: [],                                       # Parametros ::= \e
    11: lambda h: [Param(h[0].lexema, h[1])] + h[2],        # Parametros ::= tipo id ListaParam
    12: lambda h: [],                                       # ListaParam ::= \e
    13: lambda h: [Param(h[1].lexema, h[2])] + h[3],        # ListaParam ::= , tipo id ListaParam
    14: lambda h: h[1],                                     # BloqFunc ::= { DefLocales }
    15: lambda h: [],                                       # DefLocales ::= \e
    16: lambda h: [h[0]] + h[1],                            # DefLocales ::= DefLocal DefLocales
    17: lambda h: h[0],                                     # DefLocal ::= DefVar
    18: lambda h: h[0],                                     # DefLocal ::= Sentencia
    19: lambda h: [],                                       # Sentencias ::= \e
    20: lambda h: [h[0]] + h[1],                            # Sentencias ::= Sentencia Sentencias
    21: lambda h: Asignacion(h[0], h[2]),                   # Sentencia ::= id = Expresion ;
    22: lambda h: If(h[2], h[4], h[5], h[0]),               # Sentencia ::= if ( Expresion ) SentenciaBloque Otro
    23: lambda h: While(h[2], h[4], h[0]),                  # Sentencia ::= while ( Expresion ) Bloque
    24: lambda h: Return(h[1], h[0]),                       # Sentencia ::= return ValorRegresa ;
    25: lambda h: h[0],                                     # Sentencia ::= LlamadaFunc ;
    26: lambda h: None,                                     # Otro ::= \e
    27: lambda h: h[1],                                     # Otro ::= else SentenciaBloque
    28: lambda h: h[1],                                     # Bloque ::= { Sentencias }
    29: lambda h: None,                                     # ValorRegresa ::= \e
    30: lambda h: h[0],                                     # ValorRegresa ::= Expresion
    31: lambda h: [],                                       # Argumentos ::= \e
    32: lambda h: [h[0]] + h[1],                            # Argumentos ::= Expresion ListaArgumentos
    33: lambda h: [],                                       # ListaArgumentos ::= \e
    34: lambda h: [h[1]] + h[2],                            # ListaArgumentos ::= , Expresion ListaArgumentos
    35: lambda h: h[0],                                     # Termino ::= LlamadaFunc
    36: lambda h: Var(h[0]),                                # Termino ::= identificador
    37: lambda h: Literal(h[0], "int"),                     # Termino ::= entero
    38: lambda h: Literal(h[0], "float"),                   # Termino ::= real
    39: lambda h: Literal(h[0], "string"),                  # Termino ::= cadena
    40: lambda h: Llamada(h[0], h[2]),                      # LlamadaFunc ::= id ( Argumentos )
    41: lambda h: [h[0]],                                   # SentenciaBloque ::= Sentencia
    42: lambda h: h[0],                                     # SentenciaBloque ::= Bloque
    43: lambda h: h[1],                                     # Expresion ::= ( Expresion )
    44: lambda h: UnOp(h[0], h[1]),                         # Expresion ::= opSuma Expresion
    45: lambda h: UnOp(h[0], h[1]),                         # Expresion ::= opNot Expresion
    46: lambda h: BinOp(h[1], h[0], h[2]),                  # Expresion ::= Expresion opMul Expresion
    47: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opSuma
    48: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opRelac
    49: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opIgualdad
    50: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opAnd
    51: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opOr
    52: lambda h: h[0],                                     # Expresion ::= Termino
}


def construir(numero_regla, hijos):
    """Valor del no terminal que se acaba de reducir por la regla dada."""
    return ACCIONES[numero_regla](hijos)


# ------------------------------------------------------- impresion
def _t(n):
    """Texto ' : tipo' si el nodo ya fue anotado por el semantico."""
    tipo = getattr(n, "tipo", None)
    return f" : {tipo}" if tipo else ""


def _bloque(lista, nivel, out):
    for s in lista:
        _lineas(s, nivel, out)


def _lineas(n, nivel, out):
    sp = "  " * nivel
    if isinstance(n, Programa):
        out.append(f"{sp}Programa")
        _bloque(n.definiciones, nivel + 1, out)
    elif isinstance(n, DefVar):
        out.append(f"{sp}DefVar {n.tipo} " + ", ".join(t.lexema for t in n.nombres))
    elif isinstance(n, DefFunc):
        ps = ", ".join(f"{p.tipo} {p.nombre.lexema}" for p in n.params)
        out.append(f"{sp}DefFunc {n.tipo} {n.nombre.lexema}({ps})")
        _bloque(n.cuerpo, nivel + 1, out)
    elif isinstance(n, Asignacion):
        out.append(f"{sp}Asignacion {n.nombre.lexema} =")
        _lineas(n.expr, nivel + 1, out)
    elif isinstance(n, If):
        out.append(f"{sp}If")
        out.append(f"{sp}  condicion:")
        _lineas(n.cond, nivel + 2, out)
        out.append(f"{sp}  entonces:")
        _bloque(n.entonces, nivel + 2, out)
        if n.sino is not None:
            out.append(f"{sp}  sino:")
            _bloque(n.sino, nivel + 2, out)
    elif isinstance(n, While):
        out.append(f"{sp}While")
        out.append(f"{sp}  condicion:")
        _lineas(n.cond, nivel + 2, out)
        out.append(f"{sp}  cuerpo:")
        _bloque(n.cuerpo, nivel + 2, out)
    elif isinstance(n, Return):
        out.append(f"{sp}Return")
        if n.expr is not None:
            _lineas(n.expr, nivel + 1, out)
    elif isinstance(n, Llamada):
        out.append(f"{sp}Llamada {n.nombre.lexema}{_t(n)}")
        _bloque(n.args, nivel + 1, out)
    elif isinstance(n, Var):
        out.append(f"{sp}Var {n.token.lexema}{_t(n)}")
    elif isinstance(n, Literal):
        out.append(f"{sp}Literal {n.token.lexema} : {n.tipo}")
    elif isinstance(n, BinOp):
        out.append(f"{sp}BinOp {n.op.lexema}{_t(n)}")
        _lineas(n.izq, nivel + 1, out)
        _lineas(n.der, nivel + 1, out)
    elif isinstance(n, UnOp):
        out.append(f"{sp}UnOp {n.op.lexema}{_t(n)}")
        _lineas(n.expr, nivel + 1, out)
    else:
        out.append(f"{sp}{n!r}")


def imprimir(raiz):
    """Texto del arbol, un nodo por renglon, con sangria por nivel."""
    out = []
    _lineas(raiz, 0, out)
    return "\n".join(out)
