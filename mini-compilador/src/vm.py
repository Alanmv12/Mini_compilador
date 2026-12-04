"""
Maquina virtual de pila: carga y ejecuta el ensamblador que genera codegen.py.

Sirve para comprobar que el codigo generado hace lo que debe: se ejecuta
desde la linea de comandos con --ejecutar.

Modelo:
  * una pila de operandos compartida;
  * un marco por llamada con sus variables locales (parametros primero);
  * las variables globales en un diccionario.
"""

import json


class ErrorEjecucion(Exception):
    pass


class Funcion:
    def __init__(self, nombre, nparams, nlocales):
        self.nombre = nombre
        self.nparams = nparams
        self.nlocales = nlocales
        self.codigo = []        # lista de (op, arg1, arg2)
        self.etiquetas = {}     # etiqueta -> indice en codigo


class Maquina:
    def __init__(self):
        self.globales = {}
        self.funciones = {}
        self.entrada = None


def _valor(texto):
    """Interpreta una constante del ensamblador: entero, real o "cadena"."""
    if texto.startswith('"'):
        return json.loads(texto)
    try:
        return int(texto)
    except ValueError:
        return float(texto)


def cargar(texto):
    m = Maquina()
    actual = None
    for n, crudo in enumerate(texto.splitlines(), 1):
        linea = crudo.strip()
        if not linea or linea.startswith(";"):
            continue
        partes = linea.split(None, 2)
        if linea.startswith(".global"):
            _, nombre, tipo = partes
            m.globales[nombre] = {"int": 0, "bool": 0, "float": 0.0, "string": ""}[tipo]
        elif linea.startswith(".entry"):
            m.entrada = partes[1]
        elif linea.startswith(".func"):
            _, nombre, np_, nl = linea.split()
            actual = Funcion(nombre, int(np_), int(nl))
            m.funciones[nombre] = actual
        elif linea.startswith(".endfunc"):
            actual = None
        elif linea.endswith(":"):
            actual.etiquetas[linea[:-1]] = len(actual.codigo)
        else:
            if actual is None:
                raise ErrorEjecucion(f"linea {n}: instruccion fuera de una funcion")
            op = partes[0]
            arg1 = partes[1] if len(partes) > 1 else None
            arg2 = partes[2] if len(partes) > 2 else None
            actual.codigo.append((op, arg1, arg2))
    return m


def _div_entera(a, b):
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def ejecutar(texto, salida=print, max_pasos=5_000_000, max_llamadas=2000):
    """Ejecuta el programa; regresa el valor que regresa main."""
    m = cargar(texto)
    if m.entrada is None:
        raise ErrorEjecucion("el programa no tiene funcion 'main'")
    if m.funciones[m.entrada].nparams != 0:
        raise ErrorEjecucion("'main' no debe recibir parametros")

    pila = []
    marcos = []          # cada marco: [funcion, pc, locales]
    glob = dict(m.globales)

    def llamar(nombre, nargs):
        f = m.funciones[nombre]
        if len(marcos) >= max_llamadas:
            raise ErrorEjecucion("desbordamiento de pila (recursion demasiado profunda)")
        locales = [0] * f.nlocales
        for i in range(nargs - 1, -1, -1):
            locales[i] = pila.pop()
        marcos.append([f, 0, locales])

    llamar(m.entrada, 0)
    resultado = 0
    pasos = 0
    while marcos:
        marco = marcos[-1]
        f, pc, loc = marco
        op, a1, a2 = f.codigo[pc]
        marco[1] = pc + 1
        pasos += 1
        if pasos > max_pasos:
            raise ErrorEjecucion("se excedio el limite de pasos (posible ciclo infinito)")

        if op == "PUSH":
            pila.append(_valor(a1 if a2 is None else a1 + " " + a2))
        elif op == "LOADG":
            pila.append(glob[a1])
        elif op == "STOREG":
            glob[a1] = pila.pop()
        elif op == "LOADL":
            pila.append(loc[int(a1)])
        elif op == "STOREL":
            loc[int(a1)] = pila.pop()
        elif op in ("ADD", "SUB", "MUL", "DIVI", "DIVF",
                    "LT", "LE", "GT", "GE", "EQ", "NE"):
            b, a = pila.pop(), pila.pop()
            if op == "ADD":
                pila.append(a + b)
            elif op == "SUB":
                pila.append(a - b)
            elif op == "MUL":
                pila.append(a * b)
            elif op in ("DIVI", "DIVF"):
                if b == 0:
                    raise ErrorEjecucion("division entre cero")
                pila.append(_div_entera(a, b) if op == "DIVI" else a / b)
            else:
                r = {"LT": a < b, "LE": a <= b, "GT": a > b,
                     "GE": a >= b, "EQ": a == b, "NE": a != b}[op]
                pila.append(1 if r else 0)
        elif op == "NEG":
            pila.append(-pila.pop())
        elif op == "NOT":
            pila.append(0 if pila.pop() else 1)
        elif op == "ITOF":
            pila.append(float(pila.pop()))
        elif op == "JMP":
            marco[1] = f.etiquetas[a1]
        elif op == "JZ":
            if not pila.pop():
                marco[1] = f.etiquetas[a1]
        elif op == "JNZ":
            if pila.pop():
                marco[1] = f.etiquetas[a1]
        elif op == "CALL":
            llamar(a1, int(a2))
        elif op == "RET":
            resultado = pila.pop()
            marcos.pop()
            if marcos:
                pila.append(resultado)
        elif op == "POP":
            pila.pop()
        elif op == "PRINT":
            n = int(a1)
            valores = pila[len(pila) - n:] if n else []
            del pila[len(pila) - n:]
            salida(" ".join(str(v) for v in valores))
        else:
            raise ErrorEjecucion(f"instruccion desconocida '{op}'")
    return resultado
