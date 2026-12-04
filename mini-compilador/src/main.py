"""
Mini compilador: lexico + sintactico LR(1) + semantico + generacion de codigo.

Uso:
    python src/main.py programa.txt
    python src/main.py programa.txt --ejecutar
    python src/main.py programa.txt --tokens --traza --arbol --simbolos --asm
    python src/main.py programa.txt -o salida.asm
    python src/main.py programa.txt --gramatica otra_carpeta
"""

import argparse
import sys
from pathlib import Path

import arbol
import gramatica
from compilador import compilar
from lexico import tokenizar
from vm import ErrorEjecucion, ejecutar

RAIZ = Path(__file__).resolve().parent.parent


def _estado_etapas(c):
    """Lineas de resumen: que paso en cada etapa."""
    lex = len([e for e in c.errores if e.fase == "lexico"])
    sem = len([e for e in c.errores if e.fase == "semantico"])
    sint = c.sintactico.sintaxis_ok
    return [
        ("Lexico", "OK" if lex == 0 else f"{lex} error(es)"),
        ("Sintactico", "OK" if sint else "ERROR (se detuvo el analisis)"),
        ("Semantico", "omitido" if c.semantico is None
         else ("OK" if sem == 0 else f"{sem} error(es)")),
        ("Codigo", f"generado ({c.num_instrucciones} instrucciones)" if c.asm
         else "omitido"),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo", help="programa fuente a compilar")
    ap.add_argument("-g", "--gramatica", default=str(RAIZ / "gramatica"),
                    help="carpeta con compilador.inf y compilador.lr")
    ap.add_argument("--tokens", action="store_true", help="mostrar la lista de tokens")
    ap.add_argument("--traza", action="store_true", help="mostrar la traza de la pila LR(1)")
    ap.add_argument("--arbol", action="store_true", help="mostrar el arbol sintactico")
    ap.add_argument("--simbolos", action="store_true", help="mostrar la tabla de simbolos")
    ap.add_argument("--asm", action="store_true", help="mostrar el codigo generado")
    ap.add_argument("-o", "--salida", metavar="ARCHIVO",
                    help="guardar el codigo generado en ARCHIVO")
    ap.add_argument("--ejecutar", action="store_true",
                    help="ejecutar el programa compilado en la maquina virtual")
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
    c = compilar(g, fuente, traza=args.traza)
    if args.traza:
        print()

    if args.arbol and c.sintactico.arbol is not None:
        print("=== ARBOL SINTACTICO ===")
        print(arbol.imprimir(c.sintactico.arbol))
        print()

    if args.simbolos and c.semantico is not None:
        print("=== TABLA DE SIMBOLOS ===")
        print(c.semantico.tabla_texto())
        print()

    if args.asm and c.asm:
        print("=== CODIGO GENERADO ===")
        print(c.asm)

    if c.errores:
        print("=== ERRORES ===")
        for e in c.errores:
            print(e)
        print()

    print("=== ETAPAS ===")
    for nombre, estado in _estado_etapas(c):
        print(f"{nombre + ':':<12} {estado}")
    print()

    if c.ok and args.salida:
        Path(args.salida).write_text(c.asm, encoding="utf-8")
        print(f"Codigo guardado en {args.salida}")

    if not c.ok:
        print("RESULTADO: RECHAZADO")
        return 1
    print("RESULTADO: COMPILADO")

    if args.ejecutar:
        print("\n=== EJECUCION ===")
        try:
            valor = ejecutar(c.asm)
        except ErrorEjecucion as e:
            print(f"Error de ejecucion: {e}", file=sys.stderr)
            return 3
        print(f"[main regreso {valor}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
