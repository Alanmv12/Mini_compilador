# Diseño y manejo de errores

## 1. Visión general

El programa analiza un archivo fuente de un lenguaje tipo C (funciones,
variables, `if/else`, `while`, `return`, llamadas y expresiones) en **una sola
pasada**: el analizador sintáctico LR(1) pide los tokens al léxico uno por uno,
conforme los necesita.

```
 fuente --> Lexico.siguiente() --token--> Sintactico (pila + tabla LR) --> Resultado
                 |                                   |
            errores léxicos                    errores sintácticos
```

| Módulo | Responsabilidad |
|---|---|
| `src/tokens.py` | Qué texto corresponde a qué símbolo (palabras reservadas, operadores). Clase `Token`. |
| `src/lexico.py` | Autómata que reconoce tokens y lleva línea/columna. Reporta y se recupera de errores léxicos. |
| `src/gramatica.py` | Lee `compilador.inf` (columna de cada terminal, texto de cada regla) y `compilador.lr` (tabla LR(1)). |
| `src/pila.py` | Pila de objetos: `Terminal`, `NoTerminal`, `Estado`. |
| `src/sintactico.py` | Algoritmo LR(1) dirigido por tabla; produce `Resultado` con los errores. |
| `src/main.py` | Línea de comandos: lee el archivo, imprime tokens/traza/errores y el veredicto. |

## 2. Gramática y tabla LR(1)

La gramática (52 reglas) y su tabla de 95 estados × 46 columnas vienen del
profesor (`gramatica/compilador.inf` y `compilador.lr`) y **no están escritas
en el código**: se cargan al iniciar. Las columnas 0–23 son terminales
(`identificador`, `entero`, ..., `$`) y las 24–45 no terminales.

Codificación de cada celda de la tabla:

| Valor | Significado |
|---|---|
| `0` | celda vacía → error sintáctico |
| `-1` | aceptar |
| `n < -1` | reducir por la regla de índice `-n - 2` (R1 es el índice 0) |
| `n > 0` | desplazar (columna terminal) o ir_a (columna no terminal) |

**Si el profesor cambia los IDs de los tokens** basta con reemplazar los dos
archivos de `gramatica/`; el código obtiene los números de columna por *nombre*
desde el `.inf`. Si un nombre que usa el léxico no existe en el `.inf`, el
programa lo avisa al arrancar.

> El `.inf` dice en qué columna va cada terminal pero no qué texto reconoce
> cada uno. Esa correspondencia (por ejemplo, que `int`, `float`, `void`,
> `string` y `bool` son `tipo`, o que `+` y `-` son `opSuma`) es decisión del
> léxico y se edita en `src/tokens.py`.

## 3. Algoritmo sintáctico

La pila guarda alternadamente símbolo y estado, empezando con `$ 0`. En cada
paso se consulta `tabla[estado_tope][columna_del_token]`:

- **Desplazar:** se apilan el terminal y el nuevo estado, y se pide otro token.
- **Reducir:** se sacan `2 × longitud` elementos, se consulta el `ir_a` con el
  estado que quedó en el tope, y se apilan el no terminal y su estado. No se
  consume token. Las reglas vacías (`\e`) tienen longitud 0.
- **Aceptar / error:** termina el análisis.

Con `--traza` se imprime un renglón por paso (pila, token actual, acción).

## 4. Manejo de errores

### Errores léxicos (el análisis continúa)

| Situación | Mensaje | Recuperación |
|---|---|---|
| Carácter fuera del alfabeto (`@`, `#`, ...) | `caracter no reconocido '@'` | se descarta el carácter |
| Real mal formado (`3.`) | `real mal formado '3.'` | se entrega el entero `3` y se descarta el punto |
| Cadena sin cerrar | `cadena sin cerrar` | se entrega la cadena hasta el fin de línea |
| Comentario `/* ...` sin cerrar | `comentario '/*' sin cerrar` | se ignora hasta el fin del archivo |

La recuperación está pensada para **no provocar errores sintácticos falsos**:
tras descartar el carácter o completar la cadena, el programa suele seguir
siendo sintácticamente válido. Aun así, un error léxico hace que el
resultado final no sea "ACEPTADO".

### Errores sintácticos (el análisis se detiene)

Cuando la celda de la tabla vale `0` se reporta línea y columna del token
ofensivo, qué se encontró y qué se esperaba. La lista de esperados sale de las
columnas terminales no vacías del estado actual (máximo 8, luego `...`):

```
[sintactico] linea 3, columna 13: no se esperaba '*' (opMul).
Se esperaba: 'identificador', 'entero', 'real', 'cadena', 'opSuma', 'opNot', '('
```

Si el token ofensivo es `$` el mensaje es `fin de archivo inesperado`
(típico de una llave sin cerrar).

Se decidió **detenerse en el primer error sintáctico** (sin recuperación en
modo pánico): con una tabla LR cruda, seguir después de un error produce
cascadas de mensajes que no ayudan. Aun así, después del error se termina de
leer el archivo con el léxico para no dejar sin reportar los errores léxicos
que vengan más adelante.

### Veredicto y código de salida

| Resultado | Código de salida |
|---|---|
| `ACEPTADO` (sintaxis correcta y cero errores) | 0 |
| `SINTAXIS CORRECTA, pero con N error(es) lexico(s)` | 1 |
| `RECHAZADO` (error sintáctico) | 1 |
| No se pudo abrir el archivo o cargar la gramática | 2 |

## 5. Alcance y limitaciones

- Solo análisis léxico y sintáctico: no hay análisis semántico (no se verifica
  que las variables estén declaradas ni los tipos).
- Los bloques de `if`/`while` (`{ ... }`) aceptan solo sentencias, no
  declaraciones de variables: así lo define la gramática (`R28`).
- Los errores sintácticos reportan solo el primero.
