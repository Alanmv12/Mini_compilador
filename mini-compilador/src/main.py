"""
Mini compilador: analisis lexico + sintactico LR(1) combinados.

Uso:
    python src/main.py archivo.txt
    python src/main.py archivo.txt --tokens --traza
    python src/main.py archivo.txt --gramatica otra_carpeta
"""

import argparse
import sys
from pathlib import Path

import gramatica
from lexico import tokenizar
from sintactico import analizar

RAIZ = Path(__file__).resolve().parent.parent


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo", help="programa fuente a analizar")
    ap.add_argument("-g", "--gramatica", default=str(RAIZ / "gramatica"),
                    help="carpeta con compilador.inf y compilador.lr")
    ap.add_argument("--tokens", action="store_true", help="mostrar la lista de tokens")
    ap.add_argument("--traza", action="store_true", help="mostrar la traza de la pila")
    args = ap.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    try:
        with open(args.archivo, encoding="utf-8") as f:
            fuente = f.read()
        g = gramatica.cargar(args.gramatica)
    except (OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2

    print(f"Archivo:   {args.archivo}")
    print(f"Gramatica: {g.num_reglas} reglas, "
          f"tabla de {g.num_estados} estados x {g.num_columnas} columnas\n")

    if args.tokens:
        tokens, _ = tokenizar(fuente, g.columnas)
        print("=== TOKENS ===")
        print(f"{'linea:col':<10} {'columna':>7}  {'simbolo':<14} lexema")
        for t in tokens:
            print(f"{t.linea}:{t.col:<8} {t.columna:>7}  {t.simbolo:<14} {t.lexema}")
        print()

    if args.traza:
        print("=== TRAZA LR(1) ===")
    res = analizar(g, fuente, traza=args.traza)
    if args.traza:
        print()

    if res.errores:
        print("=== ERRORES ===")
        for e in res.errores:
            print(e)
        print()

    if res.ok:
        print(f"RESULTADO: ACEPTADO ({len(res.reglas)} reducciones)")
        return 0
    if res.sintaxis_ok:
        print(f"RESULTADO: SINTAXIS CORRECTA, pero con {len(res.errores_lexicos)} "
              f"error(es) lexico(s)")
    else:
        print("RESULTADO: RECHAZADO")
    return 1


if __name__ == "__main__":
    sys.exit(main())
