"""
Generador de codigo.

Recorre el arbol (ya anotado por el semantico) y produce ensamblador para
una maquina de pila (ver vm.py, que lo ejecuta). Es el mismo estilo de
codigo que produce, por ejemplo, la JVM: los operandos se apilan, cada
instruccion consume los de la cima y deja su resultado.

Formato del ensamblador (un elemento por renglon):

    .global NOMBRE TIPO        variable global (valor inicial 0 / 0.0 / "")
    .entry main                funcion con la que inicia la ejecucion
    .func NOMBRE NPARAMS NLOC  inicio de funcion (NLOC = parametros + locales)
    .endfunc
    Ln:                        etiqueta (destino de saltos)
    OP [argumentos]            instruccion

Instrucciones:
    PUSH c            apila una constante (entero, real o "cadena")
    LOADG n / STOREG n    lee / escribe la variable global n
    LOADL i / STOREL i    lee / escribe la ranura local i del marco actual
    ADD SUB MUL DIVI DIVF NEG     aritmetica (DIVI: division entera)
    ITOF              convierte el entero de la cima a real
    LT LE GT GE EQ NE comparaciones (dejan 1 o 0)
    NOT               negacion logica
    JMP L / JZ L / JNZ L  salto incondicional / si la cima es 0 / si no es 0
    CALL f n          llama a f con los n argumentos apilados
    RET               regresa la cima de la pila al que llamo
    POP               descarta la cima
    PRINT n           imprime los n valores de la cima (funcion imprime)

Toda funcion deja un valor al regresar (las void regresan 0), por eso una
llamada usada como sentencia termina con POP.
"""

import json

import arbol as A

OPS_ARIT = {"+": "ADD", "-": "SUB", "*": "MUL"}
OPS_COMP = {"<": "LT", "<=": "LE", ">": "GT", ">=": "GE", "==": "EQ", "!=": "NE"}


class Generador:
    def __init__(self):
        self.codigo = []
        self.n_etiqueta = 0
        self.funcion = None

    # ------------------------------------------------------- utilidades
    def emit(self, texto):
        self.codigo.append("    " + texto)

    def etiqueta(self):
        self.n_etiqueta += 1
        return f"L{self.n_etiqueta}"

    def poner(self, etiqueta):
        self.codigo.append(f"{etiqueta}:")

    def convertir(self, origen, destino):
        """Inserta ITOF cuando un entero se usa donde se necesita un real."""
        if origen == "int" and destino == "float":
            self.emit("ITOF")

    @property
    def num_instrucciones(self):
        return sum(1 for l in self.codigo
                   if l.startswith("    ") and not l.lstrip().startswith(";"))

    # --------------------------------------------------------- programa
    def generar(self, programa):
        cab = ["; Codigo generado por mini-compilador (maquina de pila)"]
        for d in programa.definiciones:
            if isinstance(d, A.DefVar):
                for tok in d.nombres:
                    cab.append(f".global {tok.lexema} {d.tipo}")
        if any(isinstance(d, A.DefFunc) and d.nombre.lexema == "main"
               for d in programa.definiciones):
            cab.append(".entry main")
        self.codigo = []
        for d in programa.definiciones:
            if isinstance(d, A.DefFunc):
                self._funcion(d)
        return "\n".join(cab + [""] + self.codigo) + "\n"

    def _funcion(self, d):
        self.funcion = d
        self.codigo.append(f".func {d.nombre.lexema} {len(d.params)} {d.nlocales}")
        for s in d.cuerpo:
            if not isinstance(s, A.DefVar):
                self._sentencia(s)
        # si el flujo llega al final sin return, se regresa 0
        self.emit("PUSH 0")
        self.emit("RET")
        self.codigo.append(".endfunc")
        self.codigo.append("")

    # -------------------------------------------------------- sentencias
    def _sentencia(self, s):
        if isinstance(s, A.Asignacion):
            self._expr(s.expr)
            self.convertir(s.expr.tipo, s.simbolo.tipo)
            self._guardar(s.simbolo)
        elif isinstance(s, A.If):
            self._if(s)
        elif isinstance(s, A.While):
            inicio, fin = self.etiqueta(), self.etiqueta()
            self.poner(inicio)
            self._expr(s.cond)
            self.emit(f"JZ {fin}")
            for x in s.cuerpo:
                self._sentencia(x)
            self.emit(f"JMP {inicio}")
            self.poner(fin)
        elif isinstance(s, A.Return):
            if s.expr is None:
                self.emit("PUSH 0")
            else:
                self._expr(s.expr)
                self.convertir(s.expr.tipo, self.funcion.tipo)
            self.emit("RET")
        elif isinstance(s, A.Llamada):
            self._llamada(s)
            if s.simbolo.categoria != "predefinida":
                self.emit("POP")            # se descarta el valor que regresa

    def _if(self, s):
        self._expr(s.cond)
        if s.sino is None:
            fin = self.etiqueta()
            self.emit(f"JZ {fin}")
            for x in s.entonces:
                self._sentencia(x)
            self.poner(fin)
        else:
            sino, fin = self.etiqueta(), self.etiqueta()
            self.emit(f"JZ {sino}")
            for x in s.entonces:
                self._sentencia(x)
            self.emit(f"JMP {fin}")
            self.poner(sino)
            for x in s.sino:
                self._sentencia(x)
            self.poner(fin)

    # ------------------------------------------------------- expresiones
    def _cargar(self, sim):
        if sim.categoria == "global":
            self.emit(f"LOADG {sim.nombre}")
        else:
            self.emit(f"LOADL {sim.indice}")

    def _guardar(self, sim):
        if sim.categoria == "global":
            self.emit(f"STOREG {sim.nombre}")
        else:
            self.emit(f"STOREL {sim.indice}")

    def _llamada(self, e):
        sim = e.simbolo
        for i, a in enumerate(e.args):
            self._expr(a)
            if sim.params is not None:
                self.convertir(a.tipo, sim.params[i])
        if sim.categoria == "predefinida":
            self.emit(f"PRINT {len(e.args)}")
        else:
            self.emit(f"CALL {sim.nombre} {len(e.args)}")

    def _expr(self, e):
        if isinstance(e, A.Literal):
            lex = e.token.lexema
            if e.tipo == "int":
                self.emit(f"PUSH {int(lex)}")
            elif e.tipo == "float":
                self.emit(f"PUSH {float(lex)!r}")
            else:
                self.emit("PUSH " + json.dumps(lex[1:-1], ensure_ascii=False))
        elif isinstance(e, A.Var):
            self._cargar(e.simbolo)
        elif isinstance(e, A.Llamada):
            self._llamada(e)
        elif isinstance(e, A.UnOp):
            self._expr(e.expr)
            if e.op.simbolo == "opNot":
                self.emit("NOT")
            elif e.op.lexema == "-":
                self.emit("NEG")
            # el '+' unario no genera instruccion
        else:
            self._binario(e)

    def _operandos(self, e, tipo):
        """Genera los dos operandos convertidos al tipo indicado."""
        self._expr(e.izq)
        self.convertir(e.izq.tipo, tipo)
        self._expr(e.der)
        self.convertir(e.der.tipo, tipo)

    def _binario(self, e):
        op, simbolo = e.op.lexema, e.op.simbolo
        if simbolo in ("opSuma", "opMul"):
            self._operandos(e, e.tipo)
            if op == "/":
                self.emit("DIVF" if e.tipo == "float" else "DIVI")
            else:
                self.emit(OPS_ARIT[op])
        elif simbolo in ("opRelac", "opIgualdad"):
            numericos = e.izq.tipo in ("int", "float") and e.der.tipo in ("int", "float")
            mixto = "float" in (e.izq.tipo, e.der.tipo)
            self._operandos(e, "float" if numericos and mixto else None)
            self.emit(OPS_COMP[op])
        elif op == "&&":                    # con cortocircuito
            falso, fin = self.etiqueta(), self.etiqueta()
            self._expr(e.izq)
            self.emit(f"JZ {falso}")
            self._expr(e.der)
            self.emit(f"JZ {falso}")
            self.emit("PUSH 1")
            self.emit(f"JMP {fin}")
            self.poner(falso)
            self.emit("PUSH 0")
            self.poner(fin)
        else:                               # ||, con cortocircuito
            verdad, fin = self.etiqueta(), self.etiqueta()
            self._expr(e.izq)
            self.emit(f"JNZ {verdad}")
            self._expr(e.der)
            self.emit(f"JNZ {verdad}")
            self.emit("PUSH 0")
            self.emit(f"JMP {fin}")
            self.poner(verdad)
            self.emit("PUSH 1")
            self.poner(fin)


def generar(programa):
    """Regresa (texto_ensamblador, numero_de_instrucciones)."""
    g = Generador()
    texto = g.generar(programa)
    return texto, g.num_instrucciones
