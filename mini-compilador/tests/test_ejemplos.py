import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import arbol as A                     # noqa: E402
import gramatica                      # noqa: E402
from compilador import compilar       # noqa: E402
from lexico import tokenizar          # noqa: E402
from vm import ErrorEjecucion, ejecutar  # noqa: E402

G = gramatica.cargar(RAIZ / "gramatica")


def ejemplo(nombre):
    return (RAIZ / "ejemplos" / nombre).read_text(encoding="utf-8")


def correr(nombre):
    return compilar(G, ejemplo(nombre))


def salida_de(fuente):
    """Compila y ejecuta; regresa (lineas_impresas, valor_de_main)."""
    c = compilar(G, fuente)
    assert c.ok, [str(e) for e in c.errores]
    impreso = []
    valor = ejecutar(c.asm, salida=impreso.append)
    return impreso, valor


class TestValidos(unittest.TestCase):
    def test_todos_compilan(self):
        for n in ("valido_01_basico.txt", "valido_02_control.txt",
                  "valido_03_recursion.txt"):
            with self.subTest(n):
                c = correr(n)
                self.assertTrue(c.ok, [str(e) for e in c.errores])
                self.assertGreater(c.num_instrucciones, 0)


class TestLexico(unittest.TestCase):
    def test_tokens_basicos(self):
        toks, errs = tokenizar('int a1 = 3.14 >= "hi" ; // fin', G.columnas)
        self.assertEqual([t.simbolo for t in toks],
                         ["tipo", "identificador", "=", "real", "opRelac",
                          "cadena", ";"])
        self.assertEqual(errs, [])

    def test_comentario_bloque_sin_cerrar(self):
        _, errs = tokenizar("int x; /* nunca cierra", G.columnas)
        self.assertEqual(len(errs), 1)

    def test_errores_lexicos_con_recuperacion(self):
        c = correr("error_lexico_01_caracteres.txt")
        self.assertTrue(c.sintactico.sintaxis_ok)       # se recupera y sigue
        self.assertFalse(c.ok)
        self.assertEqual([(e.linea, e.columna) for e in c.errores],
                         [(3, 10), (4, 9), (5, 11)])

    def test_cadena_sin_cerrar(self):
        c = correr("error_lexico_02_cadena.txt")
        self.assertFalse(c.ok)
        self.assertEqual(len([e for e in c.errores if e.fase == "lexico"]), 1)


class TestSintactico(unittest.TestCase):
    def test_falta_punto_coma(self):
        c = correr("error_sintactico_01_punto_coma.txt")
        self.assertFalse(c.sintactico.sintaxis_ok)
        self.assertEqual((c.errores[0].linea, c.errores[0].columna), (4, 5))
        self.assertIsNone(c.semantico)          # sin arbol no hay semantico

    def test_falta_llave(self):
        c = correr("error_sintactico_02_llave.txt")
        self.assertIn("fin de archivo", c.errores[0].mensaje)

    def test_expresion_incompleta(self):
        c = correr("error_sintactico_03_expresion.txt")
        self.assertEqual((c.errores[0].linea, c.errores[0].columna), (3, 13))


class TestArbol(unittest.TestCase):
    def arbol_de(self, expr):
        c = compilar(G, f"int main() {{ int x; x = {expr}; return x; }}")
        return c.sintactico.arbol.definiciones[0].cuerpo[1].expr

    def test_precedencia(self):
        e = self.arbol_de("1 + 2 * 3")
        self.assertEqual(e.op.lexema, "+")
        self.assertEqual(e.der.op.lexema, "*")

    def test_asociatividad_izquierda(self):
        e = self.arbol_de("10 - 3 - 2")
        self.assertEqual(e.op.lexema, "-")
        self.assertIsInstance(e.izq, A.BinOp)           # (10 - 3) - 2
        self.assertIsInstance(e.der, A.Literal)

    def test_and_antes_que_or(self):
        e = self.arbol_de("1 || 0 && 0")
        self.assertEqual(e.op.lexema, "||")
        self.assertEqual(e.der.op.lexema, "&&")


class TestSemantico(unittest.TestCase):
    def mensajes(self, nombre):
        return [(e.linea, e.mensaje) for e in correr(nombre).errores]

    def test_declaraciones(self):
        m = self.mensajes("error_semantico_01_declaraciones.txt")
        self.assertEqual([l for l, _ in m], [2, 6, 7, 8])
        self.assertIn("ya esta declarado", m[0][1])
        self.assertIn("no esta declarada", m[1][1])

    def test_tipos(self):
        m = self.mensajes("error_semantico_02_tipos.txt")
        self.assertEqual([l for l, _ in m], [6, 13, 15, 16, 17, 18, 19, 20, 21])

    def test_sin_codigo_si_hay_errores(self):
        self.assertIsNone(correr("error_semantico_01_declaraciones.txt").asm)


class TestGeneracionYEjecucion(unittest.TestCase):
    def test_programa_completo(self):
        impreso, valor = salida_de(ejemplo("valido_03_recursion.txt"))
        self.assertEqual(impreso, [
            "Hola, mundo",
            "suma 1..10 = 55",
            "promedio = 29.5",
            "fib(10) = 55 con 177 llamadas",
            "7 / 2 = 3  7 / 2.0 = 3.5",
            "-1 2 1 1",
        ])
        self.assertEqual(valor, 0)

    def test_division_entera_trunca_hacia_cero(self):
        impreso, _ = salida_de("int main() { imprime(-7 / 2, 7 / -2); return 0; }")
        self.assertEqual(impreso, ["-3 -3"])

    def test_cortocircuito(self):
        # el segundo operando no debe evaluarse (si no, imprimiria)
        fuente = """
        int ruido() { imprime("evaluado"); return 1; }
        int main() {
            if (0 && ruido()) imprime("no");
            if (1 || ruido()) imprime("si");
            return 0;
        }"""
        impreso, _ = salida_de(fuente)
        self.assertEqual(impreso, ["si"])

    def test_conversion_int_a_float(self):
        impreso, _ = salida_de("int main() { float f; f = 3; imprime(f, 1 + 0.5); return 0; }")
        self.assertEqual(impreso, ["3.0 1.5"])

    def test_error_de_ejecucion_division_entre_cero(self):
        c = compilar(G, "int main() { int a, b; a = 5; b = 0; imprime(a / b); return 0; }")
        self.assertTrue(c.ok)
        with self.assertRaises(ErrorEjecucion):
            ejecutar(c.asm, salida=lambda s: None)

    def test_recursion_infinita(self):
        c = compilar(G, "int f(int n) { return f(n + 1); } int main() { return f(0); }")
        with self.assertRaises(ErrorEjecucion):
            ejecutar(c.asm, salida=lambda s: None)


if __name__ == "__main__":
    unittest.main()
