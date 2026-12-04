"""
Analizador sintactico LR(1) dirigido por tabla, con pila de objetos.

El lexico se llama bajo demanda (un token a la vez), asi que ambos
analisis corren combinados en una sola pasada. En cada reduccion se
construye el nodo del arbol sintactico (ver arbol.py), de modo que al
aceptar la cadena el parser entrega tambien el arbol del programa.
"""

from dataclasses import dataclass, field

import arbol
from errores import Diagnostico
from lexico import Lexico
from pila import Pila, Terminal, NoTerminal, Estado

MAX_ESPERADOS = 8   # cuantos simbolos esperados se listan en un error


@dataclass
class Resultado:
    sintaxis_ok: bool
    errores: list = field(default_factory=list)     # lexicos + sintactico
    reglas: list = field(default_factory=list)      # numeros de regla aplicados
    arbol: object = None                            # nodo Programa (si se acepto)

    @property
    def errores_lexicos(self):
        return [e for e in self.errores if e.fase == "lexico"]

    @property
    def ok(self):
        """Programa valido: sintaxis aceptada y cero errores de cualquier tipo."""
        return self.sintaxis_ok and not self.errores


def _describe_esperados(g, estado):
    nombres = g.esperados(estado)
    texto = ", ".join(f"'{n}'" for n in nombres[:MAX_ESPERADOS])
    if len(nombres) > MAX_ESPERADOS:
        texto += ", ..."
    return texto


def analizar(g, fuente, traza=False):
    """Analiza 'fuente' con la gramatica g. Si traza=True imprime cada paso."""
    lexico = Lexico(fuente, g.columnas)
    pila = Pila()
    pila.push(Terminal("$", g.columnas["$"]))
    pila.push(Estado(0))

    resultado = Resultado(sintaxis_ok=False)
    tok = lexico.siguiente()
    paso = 0

    if traza:
        print(f"{'Paso':>4} | {'Pila':<40} | {'Entrada':<14} | Accion")

    while True:
        paso += 1
        estado = pila.top().num_estado
        accion = g.tabla[estado][tok.columna]

        if traza:
            print(f"{paso:>4} | {pila.muestra():<40} | {tok.lexema:<14} | ", end="")

        if accion == 0:                                   # ---- ERROR
            if tok.simbolo == "$":
                msg = "fin de archivo inesperado"
            else:
                msg = f"no se esperaba '{tok.lexema}' ({tok.simbolo})"
            msg += f". Se esperaba: {_describe_esperados(g, estado)}"
            resultado.errores.append(
                Diagnostico("sintactico", tok.linea, tok.col, msg))
            if traza:
                print("ERROR")
            break

        if accion == -1:                                  # ---- ACEPTAR
            resultado.sintaxis_ok = True
            resultado.arbol = pila.subtope().valor     # el <programa> reducido
            if traza:
                print("ACEPTAR")
            break

        if accion < 0:                                    # ---- REDUCIR
            regla = -accion - 2
            numero = regla + 1
            if traza:
                print(f"Reducir {g.texto_regla.get(numero, 'R' + str(numero))}")
            hijos = []
            for _ in range(g.lon_regla[regla]):
                pila.pop()                      # estado
                hijos.append(pila.pop().valor)  # simbolo: Token o nodo
            hijos.reverse()
            valor = arbol.construir(numero, hijos)
            ir_a = g.tabla[pila.top().num_estado][g.id_regla[regla]]
            if ir_a == 0:
                raise RuntimeError(
                    f"tabla LR inconsistente: sin ir_a para la regla R{numero}")
            pila.push(NoTerminal(g.nombre_regla[regla], g.id_regla[regla], valor))
            pila.push(Estado(ir_a))
            resultado.reglas.append(numero)

        else:                                             # ---- DESPLAZAR
            if traza:
                print(f"Desplazar, ir a {accion}")
            pila.push(Terminal(tok.lexema, tok.columna, tok))
            pila.push(Estado(accion))
            tok = lexico.siguiente()

    # Tras aceptar o tras un error sintactico se termina de leer el archivo
    # para no dejar sin reportar errores lexicos que vengan despues.
    while tok.simbolo != "$":
        tok = lexico.siguiente()

    resultado.errores.extend(lexico.errores)
    resultado.errores.sort(key=lambda e: (e.linea, e.columna))
    return resultado
