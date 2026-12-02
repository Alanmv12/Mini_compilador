# Mini compilador (léxico + sintáctico LR(1))

Proyecto del **Taller de Compiladores** — Universidad de Guadalajara, CUCEI.
Autor: Alan Lorenzo Muro Villegas.

Analiza programas de un lenguaje tipo C combinando un **analizador léxico**
(autómata finito) con un **analizador sintáctico LR(1)** dirigido por tabla y
con pila de objetos. La gramática y la tabla LR se cargan desde los archivos
del curso (`gramatica/compilador.inf` y `compilador.lr`).

## Requisitos

Python 3.8 o superior. No usa librerías externas.

## Uso

```bash
python src/main.py ejemplos/valido_01_basico.txt
python src/main.py ejemplos/valido_01_basico.txt --tokens      # lista de tokens
python src/main.py ejemplos/valido_01_basico.txt --traza       # traza de la pila LR(1)
python src/main.py programa.txt --gramatica otra_carpeta       # otra gramática
```

Código de salida: `0` si el programa es válido, `1` si hay errores, `2` si no
se pudo leer el archivo o la gramática.

Pruebas:

```bash
python -m unittest discover -s tests -v
```

## Ejemplo con error

`ejemplos/error_sintactico_03_expresion.txt`:

```c
int main() {
    int x;
    x = 4 + * 2;
    return x;
}
```

```
[sintactico] linea 3, columna 13: no se esperaba '*' (opMul). Se esperaba: 'identificador', 'entero', 'real', 'cadena', 'opSuma', 'opNot', '('
RESULTADO: RECHAZADO
```

## Qué reconoce

- Declaración de variables (`int a, b;`) y funciones con parámetros
- `if` / `else`, `while`, `return`, llamadas a funciones
- Expresiones con `+ - * /`, comparaciones, `== !=`, `&& ||`, `!` y paréntesis
- Enteros, reales (`3.14`), cadenas (`"hola"`) y comentarios (`//` y `/* */`)

## Estructura

```
src/          léxico, sintáctico, pila de objetos, carga de gramática, main
gramatica/    compilador.inf y compilador.lr (gramática del curso)
ejemplos/     programas válidos y con errores; salidas/ tiene su resultado
tests/        pruebas automáticas de los ejemplos
docs/         diseno.md: diseño y manejo de errores
practicas/    código de las prácticas previas (léxico, LR(1) con pila de objetos)
```

El diseño, la codificación de la tabla y el manejo de errores están en
[`docs/diseno.md`](docs/diseno.md).

## Ejemplos incluidos

| Archivo | Resultado |
|---|---|
| `valido_01_basico.txt`, `valido_02_control.txt` | ACEPTADO |
| `error_lexico_01_caracteres.txt` | errores léxicos (`#`, `3.`, `@`); la sintaxis se recupera |
| `error_lexico_02_cadena.txt` | cadena sin cerrar, que además provoca un error sintáctico |
| `error_sintactico_01_punto_coma.txt` | falta `;` |
| `error_sintactico_02_llave.txt` | falta `}` (fin de archivo inesperado) |
| `error_sintactico_03_expresion.txt` | expresión incompleta |

## Prácticas previas

`practicas/` conserva el código de las etapas anteriores, que son la base de
`src/`: el léxico del Módulo 1 (`MiniLexico.py`, `Analizador_lexico*.py`) y el
analizador LR(1) con pila de objetos de las prácticas 2 y 3
(`Analizador_sintactico_C.py` con los ejercicios `E → id + id` y
`E → id + E | id`, y `Analizador_sintactico_Ob.py` con la pila de objetos).
