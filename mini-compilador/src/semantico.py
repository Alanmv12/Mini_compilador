"""
Analizador semantico.

Recorre el arbol sintactico y comprueba lo que la gramatica no puede:

  * Declaraciones: toda variable o funcion usada debe estar declarada y
    no puede declararse dos veces en el mismo ambito.
  * Tipos: las expresiones, asignaciones, condiciones, argumentos y
    valores de retorno deben tener tipos compatibles.
  * Llamadas: la funcion existe, recibe el numero correcto de argumentos
    y una funcion void no se usa como valor.
  * Return: coincide con el tipo de la funcion.

Ademas ANOTA el arbol (cada expresion recibe su .tipo, cada variable su
.simbolo) y llena la tabla de simbolos; el generador de codigo usa ambas.

Los errores no detienen el analisis: se acumulan en self.errores. Cuando
una expresion ya tiene un error su tipo es None y los nodos que la usan
no reportan un segundo error (evita cascadas).

Ambitos:  global  ->  funcion (parametros + variables locales).
Las funciones se registran antes de revisar los cuerpos, asi que pueden
llamarse antes de su definicion y ser recursivas. Las variables globales
solo existen a partir de su declaracion (como en C).
"""

import arbol as A
from errores import Diagnostico

NUMERICOS = {"int", "float"}
LOGICOS = {"int", "bool"}          # lo que se acepta como condicion (0 = falso)


class Simbolo:
    def __init__(self, nombre, tipo, categoria, indice=None, params=None):
        self.nombre = nombre
        self.tipo = tipo            # tipo de la variable / de retorno de la funcion
        self.categoria = categoria  # global | local | param | funcion | predefinida
        self.indice = indice        # ranura (slot) en el marco, para local y param
        self.params = params        # lista de tipos (funcion); None = cualquiera

    def es_funcion(self):
        return self.categoria in ("funcion", "predefinida")


def asignable(destino, origen):
    """Se puede guardar un valor de tipo 'origen' en algo de tipo 'destino'."""
    return (destino == origen
            or (destino == "float" and origen == "int")
            or (destino == "int" and origen == "bool")
            or (destino == "bool" and origen == "int"))


class Semantico:
    def __init__(self):
        self.errores = []
        self.globales = {"imprime": Simbolo("imprime", "void", "predefinida")}
        self.locales = None         # ambito de la funcion que se revisa
        self.funcion = None
        self.nlocales = 0
        self.tabla = []             # (ambito, Simbolo) para mostrarla

    # ------------------------------------------------------- utilidades
    def _error(self, token, mensaje):
        self.errores.append(Diagnostico("semantico", token.linea, token.col, mensaje))

    def _pos(self, e):
        """Token que marca el inicio de una expresion (para ubicar errores)."""
        if isinstance(e, A.Var):
            return e.token
        if isinstance(e, A.Literal):
            return e.token
        if isinstance(e, A.Llamada):
            return e.nombre
        if isinstance(e, A.BinOp):
            return self._pos(e.izq)
        return e.op                       # UnOp

    def _buscar(self, nombre):
        if self.locales is not None and nombre in self.locales:
            return self.locales[nombre]
        return self.globales.get(nombre)

    # ---------------------------------------------------- declaraciones
    def analizar(self, programa):
        # 1) firmas de todas las funciones
        for d in programa.definiciones:
            if isinstance(d, A.DefFunc):
                self._declarar_funcion(d)
        # 2) variables globales y cuerpos, en orden
        for d in programa.definiciones:
            if isinstance(d, A.DefVar):
                self._def_var(d, local=False)
            else:
                self._funcion(d)
        return self

    def _declarar_funcion(self, d):
        nombre = d.nombre.lexema
        if nombre in self.globales:
            previo = self.globales[nombre]
            if previo.categoria == "predefinida":
                self._error(d.nombre, f"'{nombre}' es una funcion predefinida y no se puede redefinir")
            else:
                self._error(d.nombre, f"'{nombre}' ya esta declarado")
            return
        sim = Simbolo(nombre, d.tipo, "funcion", params=[p.tipo for p in d.params])
        self.globales[nombre] = sim
        d.simbolo = sim
        self.tabla.append(("global", sim))

    def _def_var(self, d, local):
        ambito = self.locales if local else self.globales
        nombre_ambito = self.funcion.nombre.lexema if local else "global"
        d.simbolos = []
        for tok in d.nombres:
            nombre = tok.lexema
            if d.tipo == "void":
                self._error(tok, f"la variable '{nombre}' no puede ser de tipo void")
            if nombre in ambito:
                donde = "en esta funcion" if local else "en el ambito global"
                self._error(tok, f"'{nombre}' ya esta declarado {donde}")
                d.simbolos.append(None)
                continue
            if local:
                sim = Simbolo(nombre, d.tipo, "local", indice=self.nlocales)
                self.nlocales += 1
            else:
                sim = Simbolo(nombre, d.tipo, "global")
            ambito[nombre] = sim
            d.simbolos.append(sim)
            self.tabla.append((nombre_ambito, sim))

    def _funcion(self, d):
        self.funcion = d
        self.locales = {}
        self.nlocales = 0
        for p in d.params:
            nombre = p.nombre.lexema
            if p.tipo == "void":
                self._error(p.nombre, f"el parametro '{nombre}' no puede ser de tipo void")
            if nombre in self.locales:
                self._error(p.nombre, f"parametro '{nombre}' repetido")
                continue
            sim = Simbolo(nombre, p.tipo, "param", indice=self.nlocales)
            self.nlocales += 1
            self.locales[nombre] = sim
            p.simbolo = sim
            self.tabla.append((d.nombre.lexema, sim))
        for item in d.cuerpo:
            if isinstance(item, A.DefVar):
                self._def_var(item, local=True)
            else:
                self._sentencia(item)
        d.nlocales = self.nlocales
        self.funcion = None
        self.locales = None

    # -------------------------------------------------------- sentencias
    def _sentencia(self, s):
        if isinstance(s, A.Asignacion):
            self._asignacion(s)
        elif isinstance(s, A.If):
            self._condicion(s.cond, "if")
            for x in s.entonces:
                self._sentencia(x)
            for x in (s.sino or []):
                self._sentencia(x)
        elif isinstance(s, A.While):
            self._condicion(s.cond, "while")
            for x in s.cuerpo:
                self._sentencia(x)
        elif isinstance(s, A.Return):
            self._return(s)
        elif isinstance(s, A.Llamada):
            self._llamada(s, como_valor=False)

    def _asignacion(self, s):
        sim = self._buscar(s.nombre.lexema)
        t = self._expr(s.expr)
        if sim is None:
            self._error(s.nombre, f"la variable '{s.nombre.lexema}' no esta declarada")
            return
        if sim.es_funcion():
            self._error(s.nombre, f"'{sim.nombre}' es una funcion, no se le puede asignar un valor")
            return
        s.simbolo = sim
        if t is not None and not asignable(sim.tipo, t):
            self._error(s.nombre, f"no se puede asignar un valor {t} a '{sim.nombre}' "
                                  f"de tipo {sim.tipo}")

    def _condicion(self, e, donde):
        t = self._expr(e)
        if t is not None and t not in LOGICOS:
            self._error(self._pos(e), f"la condicion de {donde} debe ser int o bool, no {t}")

    def _return(self, s):
        tf = self.funcion.tipo
        nombre = self.funcion.nombre.lexema
        if s.expr is None:
            if tf != "void":
                self._error(s.token, f"la funcion '{nombre}' debe regresar un valor {tf}")
            return
        t = self._expr(s.expr)
        if tf == "void":
            self._error(s.token, f"la funcion '{nombre}' es void y no puede regresar un valor")
        elif t is not None and not asignable(tf, t):
            self._error(s.token, f"'{nombre}' regresa {tf} pero se intenta regresar {t}")

    # ------------------------------------------------------- expresiones
    def _expr(self, e):
        """Revisa la expresion, anota e.tipo y lo regresa (None si hay error)."""
        if isinstance(e, A.Literal):
            return e.tipo
        if isinstance(e, A.Var):
            sim = self._buscar(e.token.lexema)
            if sim is None:
                self._error(e.token, f"la variable '{e.token.lexema}' no esta declarada")
                return None
            if sim.es_funcion():
                self._error(e.token, f"'{sim.nombre}' es una funcion; usa parentesis para llamarla")
                return None
            e.simbolo, e.tipo = sim, sim.tipo
            return e.tipo
        if isinstance(e, A.Llamada):
            return self._llamada(e, como_valor=True)
        if isinstance(e, A.UnOp):
            return self._unario(e)
        return self._binario(e)

    def _llamada(self, e, como_valor):
        nombre = e.nombre.lexema
        sim = self._buscar(nombre)
        tipos = [self._expr(a) for a in e.args]      # siempre se revisan los argumentos
        if sim is None:
            self._error(e.nombre, f"la funcion '{nombre}' no esta declarada")
            return None
        if not sim.es_funcion():
            self._error(e.nombre, f"'{nombre}' no es una funcion")
            return None
        e.simbolo = sim
        if sim.params is not None:                   # funcion del usuario
            if len(e.args) != len(sim.params):
                self._error(e.nombre, f"la funcion '{nombre}' espera {len(sim.params)} "
                                      f"argumento(s) y recibio {len(e.args)}")
            else:
                for i, (esperado, t) in enumerate(zip(sim.params, tipos), 1):
                    if t is not None and not asignable(esperado, t):
                        self._error(self._pos(e.args[i - 1]),
                                    f"argumento {i} de '{nombre}': se esperaba {esperado} y se encontro {t}")
        e.tipo = sim.tipo
        if como_valor and sim.tipo == "void":
            self._error(e.nombre, f"la funcion '{nombre}' es void y no regresa ningun valor")
            e.tipo = None
        return e.tipo

    def _unario(self, e):
        t = self._expr(e.expr)
        op = e.op.lexema
        if e.op.simbolo == "opNot":
            if t is not None and t not in LOGICOS:
                self._error(e.op, f"el operador '!' no se puede aplicar a {t}")
            e.tipo = "bool"
        else:                                         # + o - unario
            if t is None:
                return None
            if t not in NUMERICOS:
                self._error(e.op, f"el operador '{op}' no se puede aplicar a {t}")
                return None
            e.tipo = t
        return e.tipo

    def _binario(self, e):
        ti, td = self._expr(e.izq), self._expr(e.der)
        op, simbolo = e.op.lexema, e.op.simbolo
        ok = ti is not None and td is not None        # ambos operandos validos

        def invalido():
            self._error(e.op, f"el operador '{op}' no se puede aplicar a {ti} y {td}")

        if simbolo in ("opSuma", "opMul"):
            if not ok:
                return None
            if ti not in NUMERICOS or td not in NUMERICOS:
                invalido()
                return None
            if (op == "/" and isinstance(e.der, A.Literal)
                    and float(e.der.token.lexema) == 0):
                self._error(e.op, "division entre cero")
            e.tipo = "float" if "float" in (ti, td) else "int"
        elif simbolo == "opRelac":
            if ok and not (ti in NUMERICOS and td in NUMERICOS):
                invalido()
            e.tipo = "bool"
        elif simbolo == "opIgualdad":
            if ok and not ((ti in NUMERICOS and td in NUMERICOS) or ti == td
                           or (ti in LOGICOS and td in LOGICOS)):
                invalido()
            e.tipo = "bool"
        else:                                         # opAnd, opOr
            if ok and not (ti in LOGICOS and td in LOGICOS):
                invalido()
            e.tipo = "bool"
        return e.tipo

    # ------------------------------------------------- tabla de simbolos
    def tabla_texto(self):
        filas = [("Ambito", "Nombre", "Categoria", "Tipo", "Detalle")]
        for ambito, s in self.tabla:
            if s.categoria == "funcion":
                detalle = "(" + ", ".join(s.params) + ")"
            elif s.categoria in ("local", "param"):
                detalle = f"ranura {s.indice}"
            else:
                detalle = ""
            filas.append((ambito, s.nombre, s.categoria, s.tipo, detalle))
        anchos = [max(len(f[i]) for f in filas) for i in range(5)]
        return "\n".join("  ".join(c.ljust(w) for c, w in zip(f, anchos)).rstrip()
                         for f in filas)
