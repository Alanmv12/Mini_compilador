# Diseño y manejo de errores

## 1. Visión general

Compilador de un lenguaje tipo C (funciones, variables, `if/else`, `while`,
`return`, llamadas y expresiones) en cuatro etapas:

```
fuente → LÉXICO ⇄ SINTÁCTICO → árbol → SEMÁNTICO → árbol anotado → GENERADOR → ensamblador → VM
          (tokens bajo demanda)             (tabla de símbolos, tipos)       (máquina de pila)
```

El parser LR(1) pide los tokens al léxico uno por uno, así que las dos primeras
etapas corren en una sola pasada. Cada etapa solo corre si la anterior dejó algo
útil (`src/compilador.py`): sin árbol no hay semántico, y solo se genera código si
el programa no tiene ningún error.

| Módulo | Responsabilidad |
|---|---|
| `src/tokens.py` | Qué texto corresponde a qué símbolo. Clase `Token`. |
| `src/lexico.py` | Autómata que reconoce tokens y lleva línea/columna. |
| `src/gramatica.py` | Lee `compilador.inf` y `compilador.lr`. |
| `src/pila.py` | Pila de objetos `Terminal`, `NoTerminal`, `Estado`; cargan el valor del árbol. |
| `src/sintactico.py` | Algoritmo LR(1) dirigido por tabla; construye el árbol al reducir. |
| `src/arbol.py` | Nodos del árbol, acciones por regla (R1–R52) e impresión. |
| `src/semantico.py` | Tabla de símbolos y verificación de declaraciones y tipos. |
| `src/codegen.py` | Generador de ensamblador de máquina de pila. |
| `src/vm.py` | Máquina virtual que ejecuta ese ensamblador. |
| `src/compilador.py` | Une las etapas. |
| `src/main.py` | Línea de comandos. |

## 2. Gramática y tabla LR(1)

La gramática (52 reglas) y su tabla de 95 estados × 46 columnas vienen del
profesor (`gramatica/compilador.inf` y `compilador.lr`) y **no están escritas en
el código**: se cargan al iniciar. Las columnas 0–23 son terminales y las 24–45
no terminales.

| Valor de la celda | Significado |
|---|---|
| `0` | celda vacía → error sintáctico |
| `-1` | aceptar |
| `n < -1` | reducir por la regla de índice `-n - 2` (R1 es el índice 0) |
| `n > 0` | desplazar (columna terminal) o ir_a (columna no terminal) |

**Si el profesor cambia los IDs de los tokens** basta con reemplazar los dos
archivos de `gramatica/`; el código obtiene los números de columna por *nombre*
desde el `.inf`. Si falta un nombre que usa el léxico, el programa lo avisa al
arrancar.

> El `.inf` dice en qué columna va cada terminal pero no qué texto reconoce cada
> uno. Esa correspondencia (por ejemplo, que `int`, `float`, `void`, `string` y
> `bool` son `tipo`) es decisión del léxico y se edita en `src/tokens.py`.

## 3. Sintáctico y árbol

La pila guarda alternadamente símbolo y estado, empezando con `$ 0`. En cada paso
se consulta `tabla[estado_tope][columna_del_token]`:

- **Desplazar:** se apilan el terminal (con su `Token` como valor) y el nuevo estado.
- **Reducir:** se sacan `2 × longitud` elementos y se juntan los valores de los
  símbolos sacados; `arbol.construir(regla, hijos)` crea el nodo del lado izquierdo,
  que se apila junto con el estado del ir_a. Las reglas vacías tienen longitud 0.
- **Aceptar:** el valor del `<programa>` reducido es la raíz del árbol.

Nodos: `Programa`, `DefVar`, `DefFunc`, `Param`, `Asignacion`, `If`, `While`,
`Return`, `Llamada`, `Var`, `Literal`, `BinOp`, `UnOp`. Los paréntesis no generan
nodo. La precedencia (`!`/signo > `* /` > `+ -` > comparaciones > `== !=` > `&&` > `||`)
y la asociatividad izquierda ya vienen resueltas en la tabla LR.

## 4. Semántico

Dos pasadas sobre el árbol:

1. se registran las **firmas** de todas las funciones (permite llamadas hacia
   adelante y recursión);
2. en orden, se declaran las variables globales y se revisa el cuerpo de cada
   función. Parámetros y variables locales ocupan **ranuras** numeradas del marco.

Cada expresión recibe su tipo (`.tipo`) y cada variable su símbolo (`.simbolo`);
el generador de código usa ambos. La tabla de símbolos se puede ver con `--simbolos`.

Reglas de tipos:

| Operación | Operandos válidos | Resultado |
|---|---|---|
| `+ - * /` | `int`, `float` | `float` si alguno lo es, si no `int` |
| `< <= > >=` | `int`, `float` | `bool` |
| `== !=` | numéricos, mismo tipo, o `int`/`bool` | `bool` |
| `&& \|\| !` | `int`, `bool` | `bool` |
| signo `+`/`-` | `int`, `float` | mismo tipo |
| condición `if`/`while` | `int`, `bool` | — |

Asignación, argumentos y `return` aceptan: mismo tipo, `int → float`, `bool → int`
e `int → bool`. No se acepta `float → int`.

## 5. Generación de código

El generador recorre el árbol anotado y emite ensamblador para una **máquina de
pila**. Decisiones principales:

- Toda función regresa un valor (las `void` regresan 0). Una llamada usada como
  sentencia termina con `POP`; `imprime` (predefinida) usa `PRINT n`.
- Si el flujo llega al final de una función sin `return`, se regresa 0.
- Donde un `int` se usa como `float` (asignación, argumento, `return`, operación
  mixta) se inserta `ITOF`. La división es `DIVI` (entera, trunca hacia cero) si
  los dos operandos son `int` y `DIVF` en otro caso.
- `&&` y `||` usan saltos (`JZ`/`JNZ`) para **cortocircuitar**.
- `if` → `JZ` al `else`/final; `while` → etiqueta de inicio, `JZ` de salida, `JMP`
  de regreso.

Lista completa de instrucciones y directivas en el README (sección 5.6) y en el
docstring de `src/codegen.py`.

**Por qué máquina de pila:** el curso no fijó el lenguaje destino. Se eligió una
máquina de pila porque es portable y se puede ejecutar y comprobar en cualquier
equipo con la VM incluida. El generador está aislado en `codegen.py`; cambiar de
destino (por ejemplo x86) significa reemplazar solo ese módulo.

## 6. Manejo de errores

### Léxicos (el análisis continúa)

| Situación | Mensaje | Recuperación |
|---|---|---|
| Carácter fuera del alfabeto | `caracter no reconocido '@'` | se descarta |
| Real mal formado (`3.`) | `real mal formado '3.'` | se entrega el entero y se descarta el punto |
| Cadena sin cerrar | `cadena sin cerrar` | se entrega hasta el fin de línea |
| Comentario `/*` sin cerrar | `comentario '/*' sin cerrar` | se ignora hasta el fin |

La recuperación evita provocar errores sintácticos falsos cuando se puede; aun
así, un error léxico impide generar código.

### Sintácticos (el análisis se detiene)

Cuando la celda de la tabla vale `0` se reporta línea y columna del token
ofensivo, qué se encontró y qué se esperaba (máximo 8 símbolos, sacados de las
columnas terminales no vacías del estado):

```
[sintactico] linea 3, columna 13: no se esperaba '*' (opMul).
Se esperaba: 'identificador', 'entero', 'real', 'cadena', 'opSuma', 'opNot', '('
```

Si el token ofensivo es `$` el mensaje es `fin de archivo inesperado`. Se decidió
**detenerse en el primer error** (sin recuperación en modo pánico): con una tabla
LR cruda, seguir después de un error produce cascadas de mensajes inútiles. Aun
así, se termina de leer el archivo con el léxico para no dejar sin reportar los
errores léxicos posteriores.

### Semánticos (se reportan todos)

El análisis no se detiene en el primer error. Para evitar cascadas, una expresión
con error tiene tipo `None` y las que la contienen no reportan un segundo error.
Los mensajes están listados en el README (sección 7).

### De ejecución

La VM detecta división entre cero, recursión demasiado profunda (2000 llamadas) y
ciclos infinitos (5 millones de pasos).

### Código de salida

| Código | Significado |
|---|---|
| 0 | compiló sin errores (y, con `--ejecutar`, se ejecutó bien) |
| 1 | errores léxicos, sintácticos o semánticos |
| 2 | no se pudo abrir el archivo o cargar la gramática |
| 3 | error durante la ejecución |

## 7. Alcance y limitaciones

- La gramática del curso no incluye arreglos, `for`, apuntadores ni estructuras.
- Los bloques de `if`/`while` (`{ ... }`) aceptan solo sentencias, no declaraciones
  de variables (regla R28).
- Solo se reporta el primer error sintáctico.
- No se comprueba que una función no `void` regrese valor en todos sus caminos.
- La única función predefinida es `imprime`; no hay lectura de datos.
