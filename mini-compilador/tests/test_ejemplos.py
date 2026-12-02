import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import gramatica                      # noqa: E402
from lexico import tokenizar          # noqa: E402
from sintactico import analizar       # noqa: E402

G = gramatica.cargar(RAIZ / "gramatica")


def correr(nombre):
    fuente = (RAIZ / "ejemplos" / nombre).read_text(encoding="utf-8")
    return analizar(G, fuente)


class TestValidos(unittest.TestCase):
    def test_basico(self):
        self.assertTrue(correr("valido_01_basico.txt").ok)

    def test_control(self):
        self.assertTrue(correr("valido_02_control.txt").ok)


class TestErroresLexicos(unittest.TestCase):
    def test_caracteres(self):
        r = correr("error_lexico_01_caracteres.txt")
        self.assertTrue(r.sintaxis_ok)          # se recupera y sigue
        self.assertFalse(r.ok)
        self.assertEqual([(e.linea, e.columna) for e in r.errores_lexicos],
                         [(3, 10), (4, 9), (5, 11)])

    def test_cadena_sin_cerrar(self):
        r = correr("error_lexico_02_cadena.txt")
        self.assertFalse(r.ok)
        self.assertEqual(len(r.errores_lexicos), 1)


class TestErroresSintacticos(unittest.TestCase):
    def test_falta_punto_coma(self):
        r = correr("error_sintactico_01_punto_coma.txt")
        self.assertFalse(r.sintaxis_ok)
        self.assertEqual((r.errores[0].linea, r.errores[0].columna), (4, 5))

    def test_falta_llave(self):
        r = correr("error_sintactico_02_llave.txt")
        self.assertFalse(r.sintaxis_ok)
        self.assertIn("fin de archivo", r.errores[0].mensaje)

    def test_expresion_incompleta(self):
        r = correr("error_sintactico_03_expresion.txt")
        self.assertFalse(r.sintaxis_ok)
        self.assertEqual((r.errores[0].linea, r.errores[0].columna), (3, 13))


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


if __name__ == "__main__":
    unittest.main()
