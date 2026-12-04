# Mini compilador: léxico, sintáctico LR(1), semántico y generación de código

Proyecto del **Taller de Compiladores**, Universidad de Guadalajara (CUCEI).
Autor: Alan Lorenzo Muro Villegas · [github.com/Alanmv12](https://github.com/Alanmv12)

Compilador completo en Python para un lenguaje tipo C. Toma un archivo de código fuente y lo pasa por las cuatro etapas:

| Etapa | Qué hace | Módulos |
|---|---|---|
| **1. Léxico** | Divide el texto en *tokens* (`int`, `suma`, `+`, `3.14`, ...) y reporta caracteres inválidos. | `lexico.py`, `tokens.py` |
| **2. Sintáctico** | Parser LR(1) dirigido por tabla, con pila de objetos. Comprueba la estructura del programa y **construye el árbol sintáctico**. | `sintactico.py`, `pila.py`, `gramatica.py`, `arbol.py` |
| **3. Semántico** | Tabla de símbolos, declaraciones, compatibilidad de tipos, llamadas a funciones y `return`. | `semantico.py` |
| **4. Generación de código** | Produce ensamblador para una máquina de pila y lo puede **ejecutar** en una máquina virtual incluida. | `codegen.py`, `vm.py` |

Todos los errores se reportan con **línea y columna**.

## Contenido

1. [Requisitos e instalación](#1-requisitos-e-instalación)
2. [Cómo usarlo](#2-cómo-usarlo)
3. [Ejemplos con su salida](#3-ejemplos-con-su-salida)
4. [Qué lenguaje reconoce](#4-qué-lenguaje-reconoce)
5. [Cómo funciona](#5-cómo-funciona)
6. [Código fuente](#6-código-fuente)
7. [Manejo de errores](#7-manejo-de-errores)
8. [Personalizar](#8-personalizar)
9. [Pruebas](#9-pruebas)
10. [Estructura del repositorio](#10-estructura-del-repositorio)
11. [Prácticas previas](#11-prácticas-previas)
12. [Limitaciones](#12-limitaciones)

---

## 1. Requisitos e instalación

Solo necesitas **Python 3.8 o superior**. No usa librerías externas.

```bash
git clone https://github.com/Alanmv12/mini-compilador.git
cd mini-compilador
python --version        # debe ser 3.8 o mayor (en Linux/macOS puede ser python3)
```

No hay nada que instalar.

## 2. Cómo usarlo

### Compilar y ejecutar un programa

```bash
python src/main.py ejemplos/valido_01_basico.txt              # compila
python src/main.py ejemplos/valido_01_basico.txt --ejecutar   # compila y ejecuta
```

Ejecútalo siempre desde la carpeta raíz del proyecto. Si escribes tu propio programa, guárdalo en un archivo de texto (por ejemplo `mi_programa.txt`) y pásalo como argumento.

### Opciones

| Opción | Qué hace |
|---|---|
| `archivo` | Programa fuente a compilar (obligatorio). |
| `--ejecutar` | Si el programa compila, lo corre en la máquina virtual (empieza en la función `main`). |
| `--tokens` | Muestra la tabla de tokens: posición, columna de la tabla LR, símbolo y lexema. |
| `--traza` | Muestra la traza del parser LR(1): un renglón por paso con la pila, el token actual y la acción. |
| `--arbol` | Muestra el árbol sintáctico (con los tipos que agrega el semántico). |
| `--simbolos` | Muestra la tabla de símbolos. |
| `--asm` | Muestra el código generado. |
| `-o ARCHIVO`, `--salida ARCHIVO` | Guarda el código generado en un archivo. |
| `-g CARPETA`, `--gramatica CARPETA` | Usa otra gramática (carpeta con `compilador.inf` y `compilador.lr`). Por defecto, `gramatica/`. |

Las opciones se pueden combinar:

```bash
python src/main.py ejemplos/valido_03_recursion.txt --arbol --simbolos --asm --ejecutar
```

### Código de salida

| Código | Significado |
|---|---|
| `0` | Compiló sin errores (y, con `--ejecutar`, se ejecutó bien). |
| `1` | Hay errores léxicos, sintácticos o semánticos. |
| `2` | No se pudo abrir el archivo o cargar la gramática. |
| `3` | Error durante la ejecución (división entre cero, recursión infinita, ...). |

### Escribir tu propio programa

El lenguaje es un subconjunto de C. Un programa ejecutable necesita una función `main` sin parámetros:

```c
int suma(int a, int b) {
    return a + b;
}

int main() {
    imprime("2 + 3 =", suma(2, 3));
    return 0;
}
```

`imprime(...)` es una función predefinida: recibe cualquier cantidad de valores y los imprime separados por espacio. En la sección [4](#4-qué-lenguaje-reconoce) está todo lo que se puede escribir.

## 3. Ejemplos con su salida

Todas las salidas de esta sección se generaron ejecutando el programa. Las salidas completas de cada ejemplo están en `ejemplos/salidas/`.

### 3.1 Compilar y ejecutar

`ejemplos/valido_01_basico.txt`:

```c
int x;
float pi;

int suma(int a, int b) {
    int resultado;
    resultado = a + b;
    return resultado;
}

int main() {
    x = suma(2, 3);
    pi = 3.14;
    imprime("2 + 3 =", x);
    imprime("pi =", pi);
    return 0;
}
```

```
$ python src/main.py ejemplos/valido_01_basico.txt --ejecutar
Archivo:   ejemplos/valido_01_basico.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ETAPAS ===
Lexico:      OK
Sintactico:  OK
Semantico:   OK
Codigo:      generado (24 instrucciones)

RESULTADO: COMPILADO

=== EJECUCION ===
2 + 3 = 5
pi = 3.14
[main regreso 0]
```

La sección `ETAPAS` resume qué pasó en cada etapa.

### 3.2 Un programa más completo

`ejemplos/valido_03_recursion.txt` usa recursión, reales, variables globales, cadenas, `else if` y los operadores `&&`, `||` y `!`:

```c
// Recursion, reales, globales, cadenas y operadores logicos
int llamadas;

int fib(int n) {
    llamadas = llamadas + 1;
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}

float promedio(int a, int b) {
    return (a + b) / 2.0;
}

int clasifica(int n) {
    if (n < 0 || n > 100) {
        return -1;
    } else if (n >= 50 && !(n == 75)) {
        return 2;
    } else {
        return 1;
    }
}

void saluda(string nombre) {
    imprime("Hola,", nombre);
}

int main() {
    int i, suma;
    float prom;
    i = 1;
    suma = 0;
    while (i <= 10) {
        suma = suma + i;
        i = i + 1;
    }
    prom = promedio(suma, 4);
    saluda("mundo");
    imprime("suma 1..10 =", suma);
    imprime("promedio =", prom);
    imprime("fib(10) =", fib(10), "con", llamadas, "llamadas");
    imprime("7 / 2 =", 7 / 2, " 7 / 2.0 =", 7 / 2.0);
    imprime(clasifica(-5), clasifica(60), clasifica(75), clasifica(10));
    return 0;
}
```

```
$ python src/main.py ejemplos/valido_03_recursion.txt --ejecutar
Archivo:   ejemplos/valido_03_recursion.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ETAPAS ===
Lexico:      OK
Sintactico:  OK
Semantico:   OK
Codigo:      generado (133 instrucciones)

RESULTADO: COMPILADO

=== EJECUCION ===
Hola, mundo
suma 1..10 = 55
promedio = 29.5
fib(10) = 55 con 177 llamadas
7 / 2 = 3  7 / 2.0 = 3.5
-1 2 1 1
[main regreso 0]
```

Se puede comprobar a mano: `1 + 2 + ... + 10 = 55`, `(55 + 4) / 2.0 = 29.5`, `fib(10) = 55` (con 177 llamadas recursivas), `7 / 2 = 3` (división entera) y `7 / 2.0 = 3.5`.

### 3.3 Etapa 1: tokens (`--tokens`)

```
$ python src/main.py ejemplos/valido_01_basico.txt --tokens
Archivo:   ejemplos/valido_01_basico.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== TOKENS ===
linea:col  columna  simbolo        lexema
1:1              4  tipo           int
1:5              0  identificador  x
1:6             12  ;              ;
2:1              4  tipo           float
2:7              0  identificador  pi
2:9             12  ;              ;
4:1              4  tipo           int
4:5              0  identificador  suma
4:9             14  (              (
4:10             4  tipo           int
4:14             0  identificador  a
4:15            13  ,              ,
4:17             4  tipo           int
4:21             0  identificador  b
4:22            15  )              )
4:24            16  {              {
5:5              4  tipo           int
   ...

RESULTADO: COMPILADO
```

La columna `columna` es el número de columna de ese terminal en la tabla LR, tomado de `compilador.inf`.

### 3.4 Etapa 2: traza del parser (`--traza`)

Cada renglón es un paso. La pila alterna símbolo y estado. Se muestran los primeros y los últimos pasos:

```
$ python src/main.py ejemplos/valido_01_basico.txt --traza
Archivo:   ejemplos/valido_01_basico.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== TRAZA LR(1) ===
Paso | Pila                                     | Entrada        | Accion
   1 | $ 0                                      | int            | Desplazar, ir a 5
   2 | $ 0 int 5                                | x              | Desplazar, ir a 8
   3 | $ 0 int 5 x 8                            | ;              | Reducir R7 <ListaVar> ::= \e
   4 | $ 0 int 5 x 8 <ListaVar> 9               | ;              | Desplazar, ir a 12
   5 | $ 0 int 5 x 8 <ListaVar> 9 ; 12          | float          | Reducir R6 <DefVar> ::= tipo identificador <ListaVar> ;
   6 | $ 0 <DefVar> 4                           | float          | Reducir R4 <Definicion> ::= <DefVar>
   7 | $ 0 <Definicion> 3                       | float          | Desplazar, ir a 5
   8 | $ 0 <Definicion> 3 float 5               | pi             | Desplazar, ir a 8
   9 | $ 0 <Definicion> 3 float 5 pi 8          | ;              | Reducir R7 <ListaVar> ::= \e
   ...
Semantico:   OK
Codigo:      generado (24 instrucciones)

RESULTADO: COMPILADO
```

- **Desplazar, ir a N:** se mete el token y el estado N a la pila y se pide el siguiente token.
- **Reducir Rk:** se sacan de la pila los símbolos del lado derecho de la regla k, se construye su nodo del árbol y se mete el no terminal del lado izquierdo.
- **ACEPTAR:** el programa es sintácticamente válido y el árbol quedó completo.

### 3.5 Etapas 2 y 3: árbol sintáctico y tabla de símbolos

```
$ python src/main.py ejemplos/valido_01_basico.txt --arbol --simbolos
Archivo:   ejemplos/valido_01_basico.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ARBOL SINTACTICO ===
Programa
  DefVar int x
  DefVar float pi
  DefFunc int suma(int a, int b)
    DefVar int resultado
    Asignacion resultado =
      BinOp + : int
        Var a : int
        Var b : int
    Return
      Var resultado : int
  DefFunc int main()
    Asignacion x =
      Llamada suma : int
        Literal 2 : int
        Literal 3 : int
    Asignacion pi =
      Literal 3.14 : float
    Llamada imprime : void
      Literal "2 + 3 =" : string
      Var x : int
    Llamada imprime : void
      Literal "pi =" : string
      Var pi : float
    Return
      Literal 0 : int

=== TABLA DE SIMBOLOS ===
Ambito  Nombre     Categoria  Tipo   Detalle
global  suma       funcion    int    (int, int)
global  main       funcion    int    ()
global  x          global     int
global  pi         global     float
suma    a          param      int    ranura 0
suma    b          param      int    ranura 1
suma    resultado  local      int    ranura 2

=== ETAPAS ===
Lexico:      OK
Sintactico:  OK
Semantico:   OK
Codigo:      generado (24 instrucciones)

RESULTADO: COMPILADO
```

El árbol lo construye el parser; los `: int`, `: float` los agrega el semántico al revisar los tipos. En la tabla de símbolos, `ranura` es la posición de la variable dentro del marco de su función.

### 3.6 Etapa 4: código generado (`--asm`)

```
$ python src/main.py ejemplos/valido_01_basico.txt --asm
Archivo:   ejemplos/valido_01_basico.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== CODIGO GENERADO ===
; Codigo generado por mini-compilador (maquina de pila)
.global x int
.global pi float
.entry main

.func suma 2 3
    LOADL 0
    LOADL 1
    ADD
    STOREL 2
    LOADL 2
    RET
    PUSH 0
    RET
.endfunc

.func main 0 0
    PUSH 2
    PUSH 3
    CALL suma 2
    STOREG x
    PUSH 3.14
    STOREG pi
    PUSH "2 + 3 ="
    LOADG x
    PRINT 2
    PUSH "pi ="
    LOADG pi
    PRINT 2
    PUSH 0
    RET
    PUSH 0
    RET
.endfunc


=== ETAPAS ===
Lexico:      OK
Sintactico:  OK
Semantico:   OK
Codigo:      generado (24 instrucciones)

RESULTADO: COMPILADO
```

Cada instrucción está explicada en la [sección 5.6](#56-etapa-4-generación-de-código-y-máquina-virtual).

### 3.7 Errores léxicos

`ejemplos/error_lexico_01_caracteres.txt`:

```c
int main() {
    int a;
    int b#;
    a = 3.;
    b = a @ ;
    return a;
}
```

```
$ python src/main.py ejemplos/error_lexico_01_caracteres.txt
Archivo:   ejemplos/error_lexico_01_caracteres.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ERRORES ===
[lexico] linea 3, columna 10: caracter no reconocido '#'
[lexico] linea 4, columna 9: real mal formado '3.': faltan digitos despues del punto
[lexico] linea 5, columna 11: caracter no reconocido '@'

=== ETAPAS ===
Lexico:      3 error(es)
Sintactico:  OK
Semantico:   OK
Codigo:      omitido

RESULTADO: RECHAZADO
```

El léxico descarta lo que no reconoce y sigue; por eso las demás etapas sí corren. Aun así, con errores léxicos no se genera código.

### 3.8 Errores sintácticos

`ejemplos/error_sintactico_01_punto_coma.txt` (falta un `;`):

```c
int sumar(int a, int b) {
    int r;
    r = a + b
    return r;
}
```

```
$ python src/main.py ejemplos/error_sintactico_01_punto_coma.txt
Archivo:   ejemplos/error_sintactico_01_punto_coma.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ERRORES ===
[sintactico] linea 4, columna 5: no se esperaba 'return' (return). Se esperaba: 'opSuma', 'opMul', 'opRelac', 'opOr', 'opAnd', 'opIgualdad', ';', ',', ...

=== ETAPAS ===
Lexico:      OK
Sintactico:  ERROR (se detuvo el analisis)
Semantico:   omitido
Codigo:      omitido

RESULTADO: RECHAZADO
```

El error se marca en `return` (línea 4) porque ahí es donde el parser se da cuenta: después de `a + b` esperaba un operador o el `;`. Como no hay árbol, el semántico y la generación de código se omiten.

Otros casos en `ejemplos/`: `error_sintactico_02_llave.txt` (falta una `}`, da *fin de archivo inesperado*), `error_sintactico_03_expresion.txt` (`4 + * 2`) y `error_lexico_02_cadena.txt` (una cadena sin cerrar se come el `);` y provoca también un error sintáctico).

### 3.9 Errores semánticos

`ejemplos/error_semantico_02_tipos.txt`:

```c
int doble(int n) {
    return n * 2;
}

void aviso() {
    return 1;                      // una funcion void no regresa valor
}

int main() {
    int a;
    float f;
    string s;
    a = 2.5;                       // float -> int no se permite
    f = a;                         // int -> float si
    s = "hola" + 1;                // '+' no aplica a string
    a = doble(1, 2);               // numero de argumentos
    a = doble("x");                // tipo de argumento
    a = aviso();                   // void usado como valor
    if (s) a = 1;                  // condicion string
    a = 10 / 0;                    // division entre cero
    return;                        // main debe regresar un int
}
```

```
$ python src/main.py ejemplos/error_semantico_02_tipos.txt
Archivo:   ejemplos/error_semantico_02_tipos.txt
Gramatica: 52 reglas, tabla de 95 estados x 46 columnas

=== ERRORES ===
[semantico] linea 6, columna 5: la funcion 'aviso' es void y no puede regresar un valor
[semantico] linea 13, columna 5: no se puede asignar un valor float a 'a' de tipo int
[semantico] linea 15, columna 16: el operador '+' no se puede aplicar a string y int
[semantico] linea 16, columna 9: la funcion 'doble' espera 1 argumento(s) y recibio 2
[semantico] linea 17, columna 15: argumento 1 de 'doble': se esperaba int y se encontro string
[semantico] linea 18, columna 9: la funcion 'aviso' es void y no regresa ningun valor
[semantico] linea 19, columna 9: la condicion de if debe ser int o bool, no string
[semantico] linea 20, columna 12: division entre cero
[semantico] linea 21, columna 5: la funcion 'main' debe regresar un valor int

=== ETAPAS ===
Lexico:      OK
Sintactico:  OK
Semantico:   9 error(es)
Codigo:      omitido

RESULTADO: RECHAZADO
```

A diferencia del sintáctico, el semántico **reporta todos** los errores que encuentra, no solo el primero. `ejemplos/error_semantico_01_declaraciones.txt` muestra variables y funciones sin declarar y una redeclaración.

## 4. Qué lenguaje reconoce

**Programa:** una lista de definiciones. Cada definición es una variable global o una función.

```c
int x, y;                       // variables (varias con comas)

float promedio(int a, int b) {  // funciones con parámetros
    int s;                      // dentro de una función: variables y sentencias
    s = a + b;
    if (s > 10) {
        return s;
    } else {
        return 0;
    }
}
```

**Sentencias:** asignación (`x = expr;`), `if (...) ... else ...`, `while (...) { ... }`, `return expr;` o `return;`, y llamada a función (`f(a, 2);`).

**Expresiones:** `+ - * /`, comparaciones `< <= > >=`, `== !=`, `&&`, `||`, `!`, signo `+`/`-` unario, paréntesis, llamadas a función, identificadores y literales. Precedencia (de mayor a menor): `!` y signo, `* /`, `+ -`, comparaciones, `== !=`, `&&`, `||`. Los operadores binarios asocian a la izquierda.

**Tokens:**

| Token | Ejemplos |
|---|---|
| `identificador` | `x`, `total2`, `_aux` |
| `entero` | `0`, `42` |
| `real` | `3.14` (siempre con dígitos antes y después del punto) |
| `cadena` | `"hola"` (en una sola línea) |
| `tipo` | `int`, `float`, `void`, `string`, `bool` |
| reservadas | `if`, `else`, `while`, `return` |
| operadores | `+ - * / < > <= >= == != && \|\| ! =` |
| puntuación | `; , ( ) { }` |
| comentarios | `// hasta fin de línea` y `/* en bloque */` |

**Terminales y su columna** en la tabla LR (de `gramatica/compilador.inf`):

| Columna | Terminal | Columna | Terminal |
|---|---|---|---|
| 0 | `identificador` | 12 | `;` |
| 1 | `entero` | 13 | `,` |
| 2 | `real` | 14 | `(` |
| 3 | `cadena` | 15 | `)` |
| 4 | `tipo` | 16 | `{` |
| 5 | `opSuma` | 17 | `}` |
| 6 | `opMul` | 18 | `=` |
| 7 | `opRelac` | 19 | `if` |
| 8 | `opOr` | 20 | `while` |
| 9 | `opAnd` | 21 | `return` |
| 10 | `opNot` | 22 | `else` |
| 11 | `opIgualdad` | 23 | `$` |

<details>
<summary><b>Las 52 reglas de la gramática</b> (de <code>compilador.inf</code>)</summary>

```
R1 <programa> ::= <Definiciones>
R2 <Definiciones> ::= \e
R3 <Definiciones> ::= <Definicion> <Definiciones>
R4 <Definicion> ::= <DefVar>
R5 <Definicion> ::= <DefFunc>
R6 <DefVar> ::= tipo identificador <ListaVar> ;
R7 <ListaVar> ::= \e
R8 <ListaVar> ::= , identificador <ListaVar>
R9 <DefFunc> ::= tipo identificador ( <Parametros> ) <BloqFunc>
R10 <Parametros> ::= \e
R11 <Parametros> ::= tipo identificador <ListaParam>
R12 <ListaParam> ::= \e
R13 <ListaParam> ::= , tipo identificador <ListaParam>
R14 <BloqFunc> ::= { <DefLocales> }
R15 <DefLocales> ::= \e
R16 <DefLocales> ::= <DefLocal> <DefLocales>
R17 <DefLocal> ::= <DefVar>
R18 <DefLocal> ::= <Sentencia>
R19 <Sentencias> ::= \e
R20 <Sentencias> ::= <Sentencia> <Sentencias>
R21 <Sentencia> ::= identificador = <Expresion> ;
R22 <Sentencia> ::= if ( <Expresion> ) <SentenciaBloque> <Otro>
R23 <Sentencia> ::= while ( <Expresion> ) <Bloque>
R24 <Sentencia> ::= return <ValorRegresa> ;
R25 <Sentencia> ::= <LlamadaFunc> ;
R26 <Otro> ::= \e
R27 <Otro> ::= else <SentenciaBloque>
R28 <Bloque> ::= { <Sentencias> }
R29 <ValorRegresa> ::= \e
R30 <ValorRegresa> ::= <Expresion>
R31 <Argumentos> ::= \e
R32 <Argumentos> ::= <Expresion> <ListaArgumentos>
R33 <ListaArgumentos> ::= \e
R34 <ListaArgumentos> ::= , <Expresion> <ListaArgumentos>
R35 <Termino> ::= <LlamadaFunc>
R36 <Termino> ::= identificador
R37 <Termino> ::= entero
R38 <Termino> ::= real
R39 <Termino> ::= cadena
R40 <LlamadaFunc> ::= identificador ( <Argumentos> )
R41 <SentenciaBloque> ::= <Sentencia>
R42 <SentenciaBloque> ::= <Bloque>
R43 <Expresion> ::= ( <Expresion> )
R44 <Expresion> ::= opSuma <Expresion>
R45 <Expresion> ::= opNot <Expresion>
R46 <Expresion> ::= <Expresion> opMul <Expresion>
R47 <Expresion> ::= <Expresion> opSuma <Expresion>
R48 <Expresion> ::= <Expresion> opRelac <Expresion>
R49 <Expresion> ::= <Expresion> opIgualdad <Expresion>
R50 <Expresion> ::= <Expresion> opAnd <Expresion>
R51 <Expresion> ::= <Expresion> opOr <Expresion>
R52 <Expresion> ::= <Termino>
```

`\e` es la cadena vacía.
</details>

> Dentro de los bloques `{ ... }` de un `if` o un `while` solo caben sentencias, no declaraciones de variables. Así lo define la regla R28 de la gramática.

### Reglas semánticas

**Tipos:** `int`, `float`, `string`, `bool` y `void` (solo como tipo de retorno). Los literales enteros son `int`, los reales `float` y las cadenas `string`. No existen literales `bool`: un `bool` sale de una comparación o de `&&`, `||`, `!`.

| Operación | Operandos válidos | Resultado |
|---|---|---|
| `+` `-` `*` `/` | `int` o `float` | `float` si alguno es `float`; si no, `int` (y `/` entre `int` es división entera) |
| `<` `<=` `>` `>=` | `int` o `float` | `bool` |
| `==` `!=` | numéricos, dos del mismo tipo, o `int`/`bool` | `bool` |
| `&&` `\|\|` `!` | `int` o `bool` (0 es falso) | `bool` |
| `+` `-` unarios | `int` o `float` | el mismo tipo |
| condición de `if`/`while` | `int` o `bool` | |

**Asignar** (también al pasar argumentos y al regresar valores): se permite el mismo tipo, `int → float` (se convierte), `bool → int` e `int → bool`. **No** se permite `float → int`.

**Otras reglas:** todo se declara antes de usarse (las funciones se pueden llamar antes de su definición y ser recursivas); no se puede declarar dos veces un nombre en el mismo ámbito; una variable local puede ocultar a una global; las llamadas deben llevar el número y tipo de argumentos correctos; una función `void` no se puede usar como valor ni regresar uno; una función no `void` debe regresar un valor con `return`; y se detecta la división entre una constante cero.

## 5. Cómo funciona

### 5.1 Flujo general

```
 código fuente
      │
      ▼
 ┌──────────┐  token   ┌──────────────────────────┐
 │  Léxico  │ ───────▶ │  Sintáctico LR(1)        │──▶ árbol sintáctico
 │ (lexico) │ ◀─────── │  pila + tabla + arbol.py │            │
 └──────────┘ "dame    └──────────────────────────┘            ▼
      │        otro"             │                      ┌─────────────┐
      ▼                          ▼                      │  Semántico  │──▶ árbol anotado
 errores léxicos          errores sintácticos           │ (semantico) │    + tabla de símbolos
                                                        └─────────────┘            │
                                                                                   ▼
                                                        ┌─────────────┐   ┌──────────────┐
                                                        │  Generador  │──▶│ ensamblador  │──▶ vm.py
                                                        │  (codegen)  │   │ (máq. pila)  │    (--ejecutar)
                                                        └─────────────┘   └──────────────┘
```

El parser pide los tokens al léxico uno por uno, así que léxico y sintáctico trabajan en una sola pasada. Cada etapa solo corre si la anterior dejó algo útil: sin árbol no hay semántico, y solo se genera código si no hay **ningún** error (`compilador.py`).

### 5.2 Etapa 1: léxico

`lexico.py` es un autómata que recorre el texto carácter por carácter, lleva la línea y la columna, y entrega un token cada vez que se le llama (`siguiente()`). Aplica la regla de *máximo prefijo* (por ejemplo, `<=` es un solo token). Al terminar el archivo entrega el token `$`.

### 5.3 Etapa 2: sintáctico LR(1)

**La tabla.** La gramática (52 reglas) y su tabla de 95 estados × 46 columnas **no están escritas en el código**: se leen de `gramatica/compilador.lr` al iniciar. Las columnas 0 a 23 son los terminales y las 24 a 45 los no terminales. Cada celda se interpreta así:

| Valor de la celda | Significado |
|---|---|
| `0` | Vacía: error sintáctico. |
| `-1` | Aceptar. |
| `n < -1` | Reducir por la regla de índice `-n - 2` (R1 es el índice 0). |
| `n > 0` | Desplazar al estado `n` (columna terminal) o ir_a el estado `n` (columna no terminal). |

**El algoritmo.** La pila guarda, alternados, un símbolo y un estado. Empieza con `$ 0`. En cada paso se consulta `tabla[estado_del_tope][columna_del_token]`:

- **Desplazar:** se apilan el token y el nuevo estado, y se pide otro token.
- **Reducir:** se sacan `2 × longitud_de_la_regla` elementos de la pila, se consulta el ir_a con el estado que quedó en el tope, y se apilan el no terminal y su estado. No se consume token.
- **Aceptar:** termina bien. **Celda vacía:** termina con error sintáctico.

**Construcción del árbol.** Cada símbolo de la pila carga un *valor*: el `Token` (si es terminal) o el nodo del árbol (si es no terminal). Al reducir una regla, `arbol.construir(número_de_regla, hijos)` junta los valores de los símbolos del lado derecho y crea el nodo del lado izquierdo. Por ejemplo, al reducir `R47: Expresion ::= Expresion opSuma Expresion` se crea `BinOp(op, izquierda, derecha)`. Al aceptar, el valor de `<programa>` es la raíz del árbol. La precedencia y la asociatividad ya vienen resueltas en la tabla LR.

### 5.4 Etapa 3: semántico

`semantico.py` recorre el árbol en dos pasadas:

1. **Firmas:** registra todas las funciones (nombre, tipo de retorno, tipos de parámetros) para permitir llamadas hacia adelante y recursión.
2. **Cuerpos, en orden:** declara las variables globales y revisa cada función. Para cada expresión calcula su tipo y lo guarda en el nodo (`.tipo`); para cada variable guarda su símbolo (`.simbolo`), que dice si es global, local o parámetro y en qué ranura vive.

Los errores se acumulan sin detener el análisis. Cuando una expresión ya tiene error, su tipo queda en `None` y las expresiones que la contienen no reportan un segundo error, para evitar cascadas.

### 5.5 Modelo de ejecución

Las funciones tienen un *marco* con sus variables locales: primero los parámetros y después las variables declaradas, cada una en una **ranura** numerada. Las variables globales se guardan por nombre. Toda función regresa un valor (las `void` regresan 0).

### 5.6 Etapa 4: generación de código y máquina virtual

El generador (`codegen.py`) recorre el árbol anotado y emite ensamblador para una **máquina de pila**, el mismo estilo que usa la JVM: los operandos se apilan y cada instrucción consume los de la cima y deja su resultado. `1 + 2 * 3` se compila como `PUSH 1, PUSH 2, PUSH 3, MUL, ADD`.

| Instrucción | Efecto |
|---|---|
| `PUSH c` | Apila una constante (entero, real o `"cadena"`). |
| `LOADG n` / `STOREG n` | Lee / escribe la variable global `n`. |
| `LOADL i` / `STOREL i` | Lee / escribe la ranura local `i` del marco actual. |
| `ADD` `SUB` `MUL` | Aritmética sobre los dos valores de la cima. |
| `DIVI` / `DIVF` | División entera (trunca hacia cero) / división real. |
| `NEG` | Cambia de signo. |
| `ITOF` | Convierte el entero de la cima a real. Se inserta donde un `int` se usa como `float`. |
| `LT` `LE` `GT` `GE` `EQ` `NE` | Comparaciones; dejan 1 o 0. |
| `NOT` | Negación lógica. |
| `JMP L` / `JZ L` / `JNZ L` | Salto incondicional / si la cima es 0 / si no es 0. |
| `CALL f n` | Llama a `f` con los `n` argumentos apilados. |
| `RET` | Regresa la cima de la pila a quien llamó. |
| `POP` | Descarta la cima (valor de una llamada usada como sentencia). |
| `PRINT n` | Imprime los `n` valores de la cima (la función `imprime`). |

Estructuras de control: un `if` se traduce a `JZ` hacia el `else` o el final; un `while` a una etiqueta de inicio, un `JZ` de salida y un `JMP` de regreso; `&&` y `||` usan saltos para **cortocircuitar** (si el primer operando decide el resultado, el segundo no se evalúa).

Directivas: `.global nombre tipo` (variable global), `.entry main` (función inicial), `.func nombre nparams nlocales` / `.endfunc`, y etiquetas `Ln:`.

La máquina virtual (`vm.py`) carga ese texto y lo ejecuta: una pila de operandos, un marco por llamada y un diccionario de globales. Detecta división entre cero, recursión demasiado profunda y ciclos infinitos (límite de pasos).

## 6. Código fuente

Todo el código está en la carpeta `src/`. Cada bloque se puede desplegar.

### `src/main.py`: la línea de comandos

Lee los argumentos, carga la gramática, ejecuta la compilación e imprime lo que se pida (tokens, traza, árbol, símbolos, código, errores), el resumen por etapas y el resultado. Con `--ejecutar` corre el programa en la máquina virtual.

<details>
<summary>Ver <code>src/main.py</code></summary>

```python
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
```
</details>

### `src/compilador.py`: la tubería de etapas

Une las etapas en orden y decide cuáles correr según los errores que va habiendo.

<details>
<summary>Ver <code>src/compilador.py</code></summary>

```python
"""
Tuberia completa del compilador:

    fuente --> lexico + sintactico (arbol) --> semantico --> generador de codigo

Cada etapa solo corre si la anterior no encontro errores que la hagan
inutil: sin arbol (error sintactico) no hay semantico, y solo se genera
codigo si el programa no tiene ningun error.
"""

from dataclasses import dataclass, field

from codegen import generar
from semantico import Semantico
from sintactico import analizar


@dataclass
class Compilacion:
    sintactico: object                        # Resultado del parser
    semantico: object = None                  # Semantico (None si se omitio)
    errores: list = field(default_factory=list)
    asm: str = None                           # ensamblador generado
    num_instrucciones: int = 0

    @property
    def ok(self):
        return not self.errores and self.asm is not None


def compilar(gramatica, fuente, traza=False):
    res = analizar(gramatica, fuente, traza=traza)
    c = Compilacion(sintactico=res, errores=list(res.errores))

    if res.sintaxis_ok:
        c.semantico = Semantico().analizar(res.arbol)
        c.errores += c.semantico.errores
        c.errores.sort(key=lambda e: (e.linea, e.columna))

    if res.sintaxis_ok and not c.errores:
        c.asm, c.num_instrucciones = generar(res.arbol)
    return c
```
</details>

### `src/tokens.py`: qué texto es cada token

Define las palabras reservadas, los operadores y la clase `Token`. Aquí **no** hay números de columna: esos se leen del `.inf` por nombre.

<details>
<summary>Ver <code>src/tokens.py</code></summary>

```python
"""
Definicion de tokens del lenguaje.

Aqui solo se dice QUE texto corresponde a QUE simbolo (por NOMBRE).
El numero de columna de cada simbolo NO esta aqui: se lee de
gramatica/compilador.inf. Asi, si el profesor cambia los IDs de los
tokens, solo hay que reemplazar los archivos .inf / .lr y el programa
sigue funcionando sin tocar el codigo.
"""

from dataclasses import dataclass

# Palabras que el lexico entrega como el simbolo "tipo"
TIPOS_RESERVADOS = {"int", "float", "void", "string", "bool"}

# Palabras reservadas cuyo simbolo se llama igual que la palabra
PALABRAS_RESERVADAS = {"if", "while", "return", "else"}

# Operadores de 2 caracteres (se prueban primero: "maximal munch")
OPERADORES_2 = {
    "==": "opIgualdad", "!=": "opIgualdad",
    "<=": "opRelac",    ">=": "opRelac",
    "&&": "opAnd",      "||": "opOr",
}

# Operadores y puntuacion de 1 caracter
OPERADORES_1 = {
    "+": "opSuma", "-": "opSuma",
    "*": "opMul",  "/": "opMul",
    "<": "opRelac", ">": "opRelac",
    "!": "opNot",
    ";": ";", ",": ",",
    "(": "(", ")": ")",
    "{": "{", "}": "}",
    "=": "=",
}

# Simbolos que el lexico necesita que existan en compilador.inf
SIMBOLOS_REQUERIDOS = (
    {"identificador", "entero", "real", "cadena", "tipo", "$"}
    | PALABRAS_RESERVADAS
    | set(OPERADORES_2.values())
    | set(OPERADORES_1.values())
)


@dataclass
class Token:
    lexema: str     # texto tal cual aparece en el codigo fuente
    simbolo: str    # nombre del simbolo terminal (ej. "opSuma")
    columna: int    # columna de la tabla LR (segun compilador.inf)
    linea: int      # posicion en el fuente (desde 1)
    col: int

    def __repr__(self):
        return f"<{self.simbolo} '{self.lexema}' {self.linea}:{self.col}>"
```
</details>

### `src/errores.py`: la clase de los errores

Un `Diagnostico` guarda la fase (léxico, sintáctico o semántico), la línea, la columna y el mensaje.

<details>
<summary>Ver <code>src/errores.py</code></summary>

```python
"""Diagnosticos (errores) que producen el lexico y el sintactico."""

from dataclasses import dataclass


@dataclass
class Diagnostico:
    fase: str       # "lexico" | "sintactico"
    linea: int
    columna: int
    mensaje: str

    def __str__(self):
        return (f"[{self.fase}] linea {self.linea}, columna {self.columna}: "
                f"{self.mensaje}")
```
</details>

### `src/lexico.py`: el analizador léxico

<details>
<summary>Ver <code>src/lexico.py</code></summary>

```python
"""
Analizador lexico.

Lee el codigo fuente caracter por caracter y entrega un token a la vez
(siguiente()), llevando la cuenta de linea y columna. Los errores lexicos
NO detienen el analisis: se anotan en self.errores y se sigue.

Reconoce:
    identificador = letra|_ (letra|digito|_)*
    entero        = digito+
    real          = digito+ . digito+
    cadena        = " ... "   (sin saltos de linea)
    operadores y puntuacion (ver tokens.py), palabras reservadas
    comentarios   // hasta fin de linea   y   /* ... */
"""

from errores import Diagnostico
from tokens import (Token, TIPOS_RESERVADOS, PALABRAS_RESERVADAS,
                    OPERADORES_1, OPERADORES_2)


class Lexico:
    def __init__(self, fuente, columnas):
        self.fuente = fuente
        self.columnas = columnas      # nombre de simbolo -> columna LR
        self.pos = 0
        self.linea = 1
        self.col = 1
        self.errores = []

    # ---------------------------------------------------------- utilidades
    def _car(self, desfase=0):
        i = self.pos + desfase
        return self.fuente[i] if i < len(self.fuente) else ""

    def _avanzar(self, n=1):
        for _ in range(n):
            if self.pos >= len(self.fuente):
                return
            if self.fuente[self.pos] == "\n":
                self.linea += 1
                self.col = 1
            else:
                self.col += 1
            self.pos += 1

    def _error(self, linea, col, mensaje):
        self.errores.append(Diagnostico("lexico", linea, col, mensaje))

    def _token(self, lexema, simbolo, linea, col):
        return Token(lexema, simbolo, self.columnas[simbolo], linea, col)

    def _saltar_blancos_y_comentarios(self):
        while self.pos < len(self.fuente):
            c = self._car()
            if c.isspace():
                self._avanzar()
            elif c == "/" and self._car(1) == "/":
                while self._car() not in ("", "\n"):
                    self._avanzar()
            elif c == "/" and self._car(1) == "*":
                l, k = self.linea, self.col
                self._avanzar(2)
                while self.pos < len(self.fuente) and not (
                        self._car() == "*" and self._car(1) == "/"):
                    self._avanzar()
                if self.pos >= len(self.fuente):
                    self._error(l, k, "comentario '/*' sin cerrar")
                else:
                    self._avanzar(2)
            else:
                break

    # ------------------------------------------------------- reconocedores
    def _numero(self, l, k):
        f, j = self.fuente, self.pos
        while f[j:j + 1].isdigit():
            j += 1
        if f[j:j + 1] == ".":
            if f[j + 1:j + 2].isdigit():
                m = j + 1
                while f[m:m + 1].isdigit():
                    m += 1
                lexema = f[self.pos:m]
                self._avanzar(m - self.pos)
                return self._token(lexema, "real", l, k)
            # "23." -> real mal formado: se entrega el entero y se descarta el punto
            lexema = f[self.pos:j]
            self._error(l, k, f"real mal formado '{lexema}.': "
                              f"faltan digitos despues del punto")
            self._avanzar(j + 1 - self.pos)
            return self._token(lexema, "entero", l, k)
        lexema = f[self.pos:j]
        self._avanzar(j - self.pos)
        return self._token(lexema, "entero", l, k)

    def _cadena(self, l, k):
        f, j = self.fuente, self.pos + 1
        while j < len(f) and f[j] not in '"\n':
            j += 1
        if j < len(f) and f[j] == '"':
            lexema = f[self.pos:j + 1]
        else:
            lexema = f[self.pos:j]
            self._error(l, k, "cadena sin cerrar (falta '\"' antes del fin de linea)")
        self._avanzar(len(lexema))
        return self._token(lexema, "cadena", l, k)   # se entrega igual para no encadenar errores

    def _palabra(self, l, k):
        f, j = self.fuente, self.pos
        while j < len(f) and (f[j].isalnum() or f[j] == "_"):
            j += 1
        palabra = f[self.pos:j]
        self._avanzar(j - self.pos)
        if palabra in TIPOS_RESERVADOS:
            simbolo = "tipo"
        elif palabra in PALABRAS_RESERVADAS:
            simbolo = palabra
        else:
            simbolo = "identificador"
        return self._token(palabra, simbolo, l, k)

    # ------------------------------------------------------------ principal
    def siguiente(self):
        """Regresa el siguiente token; al terminar el archivo, el token '$'."""
        while True:
            self._saltar_blancos_y_comentarios()
            if self.pos >= len(self.fuente):
                return self._token("$", "$", self.linea, self.col)

            c = self._car()
            l, k = self.linea, self.col

            if c == '"':
                return self._cadena(l, k)
            if c.isdigit():
                return self._numero(l, k)
            if c.isalpha() or c == "_":
                return self._palabra(l, k)

            dos = c + self._car(1)
            if dos in OPERADORES_2:
                self._avanzar(2)
                return self._token(dos, OPERADORES_2[dos], l, k)
            if c in OPERADORES_1:
                self._avanzar()
                return self._token(c, OPERADORES_1[c], l, k)

            # caracter fuera del alfabeto: se reporta, se descarta y se sigue
            self._error(l, k, f"caracter no reconocido '{c}'")
            self._avanzar()


def tokenizar(fuente, columnas):
    """Solo lexico: regresa (lista_de_tokens_sin_$, errores)."""
    lex = Lexico(fuente, columnas)
    tokens = []
    while True:
        t = lex.siguiente()
        if t.simbolo == "$":
            break
        tokens.append(t)
    return tokens, lex.errores
```
</details>

### `src/pila.py`: la pila de objetos

La pila no guarda enteros sino objetos: `Terminal`, `NoTerminal` y `Estado`, todos hijos de `ElementoPila`. Los terminales y no terminales cargan además el valor (token o nodo del árbol) que usa el parser al reducir.

<details>
<summary>Ver <code>src/pila.py</code></summary>

```python
"""
Pila de objetos del analizador LR(1) (Practica 3).

La pila guarda objetos ElementoPila en lugar de enteros crudos:
    Terminal   -> simbolo terminal (identificador, '+', '$', ...)
    NoTerminal -> simbolo no terminal (<Expresion>, ...)
    Estado     -> estado del automata LR

Para construir el arbol sintactico, cada Terminal y NoTerminal carga un
"valor": el Token (en un terminal) o el nodo del arbol ya construido (en
un no terminal). Al reducir, esos valores se juntan para armar el nodo
del lado izquierdo de la regla.
"""

from abc import ABC, abstractmethod


class ElementoPila(ABC):
    @abstractmethod
    def muestra(self) -> str:
        """Representacion en texto del elemento."""


class Terminal(ElementoPila):
    def __init__(self, lexema: str, tipo: int, valor=None):
        self.lexema = lexema
        self.tipo = tipo
        self.valor = valor      # el Token que se desplazo

    def muestra(self) -> str:
        return self.lexema


class NoTerminal(ElementoPila):
    def __init__(self, nombre: str, tipo: int, valor=None):
        self.nombre = nombre
        self.tipo = tipo
        self.valor = valor      # nodo del arbol construido al reducir

    def muestra(self) -> str:
        return f"<{self.nombre}>"


class Estado(ElementoPila):
    def __init__(self, num_estado: int):
        self.num_estado = num_estado

    def muestra(self) -> str:
        return str(self.num_estado)


class Pila:
    def __init__(self):
        self._lista = []   # el tope es el ultimo elemento

    def push(self, elemento: ElementoPila):
        self._lista.append(elemento)

    def pop(self) -> ElementoPila:
        return self._lista.pop()

    def top(self) -> ElementoPila:
        return self._lista[-1]

    def subtope(self) -> ElementoPila:
        """Elemento justo debajo del tope."""
        return self._lista[-2]

    def vacia(self) -> bool:
        return not self._lista

    def muestra(self) -> str:
        return " ".join(e.muestra() for e in self._lista)
```
</details>

### `src/gramatica.py`: carga de `compilador.inf` y `compilador.lr`

Lee los dos archivos y arma un objeto `Gramatica` con la tabla, las longitudes de las reglas y los nombres de los terminales. Verifica que el `.inf` tenga todos los símbolos que usa el léxico. El método `esperados()` sirve para decir qué se esperaba cuando hay un error.

<details>
<summary>Ver <code>src/gramatica.py</code></summary>

```python
"""
Carga de la gramatica desde los archivos del profesor.

    compilador.inf -> nombre y columna de cada terminal + texto de cada regla
    compilador.lr  -> tabla LR(1) codificada como matriz de enteros

Codificacion de la tabla:
    0        celda vacia (error)
    -1       ACEPTAR
    n < -1   reducir por la regla de indice (-n - 2)   (R1 es el indice 0)
    n > 0    desplazar (columna terminal) / ir_a (columna no terminal)
"""

from pathlib import Path

from tokens import SIMBOLOS_REQUERIDOS


class Gramatica:
    def __init__(self, columnas, texto_regla, tabla,
                 id_regla, lon_regla, nombre_regla):
        self.columnas = columnas                  # nombre -> columna (terminales)
        self.nombre_columna = {c: n for n, c in columnas.items()}
        self.texto_regla = texto_regla            # numero de regla -> texto
        self.tabla = tabla
        self.id_regla = id_regla                  # columna del no terminal izquierdo
        self.lon_regla = lon_regla                # simbolos del lado derecho
        self.nombre_regla = nombre_regla
        self.num_terminales = max(columnas.values()) + 1

    @property
    def num_reglas(self):
        return len(self.id_regla)

    @property
    def num_estados(self):
        return len(self.tabla)

    @property
    def num_columnas(self):
        return len(self.tabla[0])

    def esperados(self, estado):
        """Nombres de los terminales que el estado acepta (para mensajes de error)."""
        fila = self.tabla[estado]
        return [self.nombre_columna[c] for c in range(self.num_terminales)
                if fila[c] != 0]


def _cargar_inf(ruta):
    columnas, texto_regla = {}, {}
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if not linea:
                continue
            if linea.startswith("R") and "::=" in linea:
                texto_regla[int(linea.split()[0][1:])] = linea
            elif "\t" in linea:
                nombre, col = linea.split("\t")
                columnas[nombre] = int(col)
    return columnas, texto_regla


def _cargar_lr(ruta):
    with open(ruta, encoding="utf-8") as f:
        lineas = [l.strip() for l in f if l.strip()]

    i = 0
    num_reglas = int(lineas[i]); i += 1
    id_regla, lon_regla, nombre_regla = [], [], []
    for _ in range(num_reglas):
        id_nt, longitud, nombre = lineas[i].split("\t")
        id_regla.append(int(id_nt))
        lon_regla.append(int(longitud))
        nombre_regla.append(nombre)
        i += 1

    num_filas, num_cols = map(int, lineas[i].split("\t")); i += 1
    tabla = []
    for _ in range(num_filas):
        fila = [int(v) for v in lineas[i].split("\t")]
        if len(fila) != num_cols:
            raise ValueError(f"{ruta}: la fila {len(tabla)} tiene {len(fila)} "
                             f"columnas, se esperaban {num_cols}")
        tabla.append(fila)
        i += 1
    return tabla, id_regla, lon_regla, nombre_regla


def cargar(directorio, nombre="compilador"):
    """Carga <directorio>/<nombre>.inf y <directorio>/<nombre>.lr"""
    d = Path(directorio)
    columnas, texto_regla = _cargar_inf(d / f"{nombre}.inf")
    tabla, id_regla, lon_regla, nombre_regla = _cargar_lr(d / f"{nombre}.lr")

    faltan = SIMBOLOS_REQUERIDOS - set(columnas)
    if faltan:
        raise ValueError(f"{nombre}.inf no define los simbolos que usa el "
                         f"lexico: {sorted(faltan)}")
    return Gramatica(columnas, texto_regla, tabla, id_regla, lon_regla, nombre_regla)
```
</details>

### `src/sintactico.py`: el parser LR(1)

El ciclo desplazar / reducir / aceptar / error. En cada reducción llama a `arbol.construir`.

<details>
<summary>Ver <code>src/sintactico.py</code></summary>

```python
"""
Analizador sintactico LR(1) dirigido por tabla, con pila de objetos.

El lexico se llama bajo demanda (un token a la vez), asi que ambos
analisis corren combinados en una sola pasada. En cada reduccion se
construye el nodo del arbol sintactico (ver arbol.py), de modo que al
aceptar la cadena el parser entrega tambien el arbol del programa.
"""

from dataclasses import dataclass, field

import arbol
from errores import Diagnostico
from lexico import Lexico
from pila import Pila, Terminal, NoTerminal, Estado

MAX_ESPERADOS = 8   # cuantos simbolos esperados se listan en un error


@dataclass
class Resultado:
    sintaxis_ok: bool
    errores: list = field(default_factory=list)     # lexicos + sintactico
    reglas: list = field(default_factory=list)      # numeros de regla aplicados
    arbol: object = None                            # nodo Programa (si se acepto)

    @property
    def errores_lexicos(self):
        return [e for e in self.errores if e.fase == "lexico"]

    @property
    def ok(self):
        """Programa valido: sintaxis aceptada y cero errores de cualquier tipo."""
        return self.sintaxis_ok and not self.errores


def _describe_esperados(g, estado):
    nombres = g.esperados(estado)
    texto = ", ".join(f"'{n}'" for n in nombres[:MAX_ESPERADOS])
    if len(nombres) > MAX_ESPERADOS:
        texto += ", ..."
    return texto


def analizar(g, fuente, traza=False):
    """Analiza 'fuente' con la gramatica g. Si traza=True imprime cada paso."""
    lexico = Lexico(fuente, g.columnas)
    pila = Pila()
    pila.push(Terminal("$", g.columnas["$"]))
    pila.push(Estado(0))

    resultado = Resultado(sintaxis_ok=False)
    tok = lexico.siguiente()
    paso = 0

    if traza:
        print(f"{'Paso':>4} | {'Pila':<40} | {'Entrada':<14} | Accion")

    while True:
        paso += 1
        estado = pila.top().num_estado
        accion = g.tabla[estado][tok.columna]

        if traza:
            print(f"{paso:>4} | {pila.muestra():<40} | {tok.lexema:<14} | ", end="")

        if accion == 0:                                   # ---- ERROR
            if tok.simbolo == "$":
                msg = "fin de archivo inesperado"
            else:
                msg = f"no se esperaba '{tok.lexema}' ({tok.simbolo})"
            msg += f". Se esperaba: {_describe_esperados(g, estado)}"
            resultado.errores.append(
                Diagnostico("sintactico", tok.linea, tok.col, msg))
            if traza:
                print("ERROR")
            break

        if accion == -1:                                  # ---- ACEPTAR
            resultado.sintaxis_ok = True
            resultado.arbol = pila.subtope().valor     # el <programa> reducido
            if traza:
                print("ACEPTAR")
            break

        if accion < 0:                                    # ---- REDUCIR
            regla = -accion - 2
            numero = regla + 1
            if traza:
                print(f"Reducir {g.texto_regla.get(numero, 'R' + str(numero))}")
            hijos = []
            for _ in range(g.lon_regla[regla]):
                pila.pop()                      # estado
                hijos.append(pila.pop().valor)  # simbolo: Token o nodo
            hijos.reverse()
            valor = arbol.construir(numero, hijos)
            ir_a = g.tabla[pila.top().num_estado][g.id_regla[regla]]
            if ir_a == 0:
                raise RuntimeError(
                    f"tabla LR inconsistente: sin ir_a para la regla R{numero}")
            pila.push(NoTerminal(g.nombre_regla[regla], g.id_regla[regla], valor))
            pila.push(Estado(ir_a))
            resultado.reglas.append(numero)

        else:                                             # ---- DESPLAZAR
            if traza:
                print(f"Desplazar, ir a {accion}")
            pila.push(Terminal(tok.lexema, tok.columna, tok))
            pila.push(Estado(accion))
            tok = lexico.siguiente()

    # Tras aceptar o tras un error sintactico se termina de leer el archivo
    # para no dejar sin reportar errores lexicos que vengan despues.
    while tok.simbolo != "$":
        tok = lexico.siguiente()

    resultado.errores.extend(lexico.errores)
    resultado.errores.sort(key=lambda e: (e.linea, e.columna))
    return resultado
```
</details>

### `src/arbol.py`: el árbol sintáctico

Define los nodos del árbol y, en `ACCIONES`, qué nodo construye cada una de las 52 reglas de la gramática. También imprime el árbol.

<details>
<summary>Ver <code>src/arbol.py</code></summary>

```python
"""
Arbol sintactico (AST).

Cada vez que el parser LR(1) reduce una regla de la gramatica se llama a
construir(numero_de_regla, hijos). 'hijos' trae, en orden, el valor de cada
simbolo del lado derecho de la regla: un Token si era un terminal, o el nodo
ya construido si era un no terminal. La funcion regresa el valor del no
terminal del lado izquierdo.

Las reglas son las de gramatica/compilador.inf (R1 ... R52).
"""

from dataclasses import dataclass
from typing import Any, List, Optional

from tokens import Token

nodo = dataclass(eq=False)   # eq=False: los nodos se comparan por identidad


# ----------------------------------------------------------------- nodos
@nodo
class Programa:
    definiciones: List[Any]


@nodo
class DefVar:
    tipo: str
    nombres: List[Token]                # identificadores declarados
    simbolos: Optional[list] = None     # los llena el semantico


@nodo
class Param:
    tipo: str
    nombre: Token
    simbolo: Any = None


@nodo
class DefFunc:
    tipo: str
    nombre: Token
    params: List[Param]
    cuerpo: List[Any]                   # DefVar y sentencias, en orden
    simbolo: Any = None
    nlocales: int = 0                   # parametros + variables locales


@nodo
class Asignacion:
    nombre: Token
    expr: Any
    simbolo: Any = None


@nodo
class If:
    cond: Any
    entonces: List[Any]
    sino: Optional[List[Any]]
    token: Token


@nodo
class While:
    cond: Any
    cuerpo: List[Any]
    token: Token


@nodo
class Return:
    expr: Optional[Any]
    token: Token


@nodo
class Llamada:                          # sirve como sentencia y como expresion
    nombre: Token
    args: List[Any]
    tipo: Optional[str] = None
    simbolo: Any = None


@nodo
class Var:
    token: Token
    tipo: Optional[str] = None
    simbolo: Any = None


@nodo
class Literal:
    token: Token
    tipo: str                           # "int" | "float" | "string"


@nodo
class BinOp:
    op: Token
    izq: Any
    der: Any
    tipo: Optional[str] = None


@nodo
class UnOp:
    op: Token
    expr: Any
    tipo: Optional[str] = None


# ------------------------------------------------- acciones por regla
# h = lista con el valor de cada simbolo del lado derecho de la regla
ACCIONES = {
    1:  lambda h: Programa(h[0]),                           # programa ::= Definiciones
    2:  lambda h: [],                                       # Definiciones ::= \e
    3:  lambda h: [h[0]] + h[1],                            # Definiciones ::= Definicion Definiciones
    4:  lambda h: h[0],                                     # Definicion ::= DefVar
    5:  lambda h: h[0],                                     # Definicion ::= DefFunc
    6:  lambda h: DefVar(h[0].lexema, [h[1]] + h[2]),       # DefVar ::= tipo id ListaVar ;
    7:  lambda h: [],                                       # ListaVar ::= \e
    8:  lambda h: [h[1]] + h[2],                            # ListaVar ::= , id ListaVar
    9:  lambda h: DefFunc(h[0].lexema, h[1], h[3], h[5]),   # DefFunc ::= tipo id ( Parametros ) BloqFunc
    10: lambda h: [],                                       # Parametros ::= \e
    11: lambda h: [Param(h[0].lexema, h[1])] + h[2],        # Parametros ::= tipo id ListaParam
    12: lambda h: [],                                       # ListaParam ::= \e
    13: lambda h: [Param(h[1].lexema, h[2])] + h[3],        # ListaParam ::= , tipo id ListaParam
    14: lambda h: h[1],                                     # BloqFunc ::= { DefLocales }
    15: lambda h: [],                                       # DefLocales ::= \e
    16: lambda h: [h[0]] + h[1],                            # DefLocales ::= DefLocal DefLocales
    17: lambda h: h[0],                                     # DefLocal ::= DefVar
    18: lambda h: h[0],                                     # DefLocal ::= Sentencia
    19: lambda h: [],                                       # Sentencias ::= \e
    20: lambda h: [h[0]] + h[1],                            # Sentencias ::= Sentencia Sentencias
    21: lambda h: Asignacion(h[0], h[2]),                   # Sentencia ::= id = Expresion ;
    22: lambda h: If(h[2], h[4], h[5], h[0]),               # Sentencia ::= if ( Expresion ) SentenciaBloque Otro
    23: lambda h: While(h[2], h[4], h[0]),                  # Sentencia ::= while ( Expresion ) Bloque
    24: lambda h: Return(h[1], h[0]),                       # Sentencia ::= return ValorRegresa ;
    25: lambda h: h[0],                                     # Sentencia ::= LlamadaFunc ;
    26: lambda h: None,                                     # Otro ::= \e
    27: lambda h: h[1],                                     # Otro ::= else SentenciaBloque
    28: lambda h: h[1],                                     # Bloque ::= { Sentencias }
    29: lambda h: None,                                     # ValorRegresa ::= \e
    30: lambda h: h[0],                                     # ValorRegresa ::= Expresion
    31: lambda h: [],                                       # Argumentos ::= \e
    32: lambda h: [h[0]] + h[1],                            # Argumentos ::= Expresion ListaArgumentos
    33: lambda h: [],                                       # ListaArgumentos ::= \e
    34: lambda h: [h[1]] + h[2],                            # ListaArgumentos ::= , Expresion ListaArgumentos
    35: lambda h: h[0],                                     # Termino ::= LlamadaFunc
    36: lambda h: Var(h[0]),                                # Termino ::= identificador
    37: lambda h: Literal(h[0], "int"),                     # Termino ::= entero
    38: lambda h: Literal(h[0], "float"),                   # Termino ::= real
    39: lambda h: Literal(h[0], "string"),                  # Termino ::= cadena
    40: lambda h: Llamada(h[0], h[2]),                      # LlamadaFunc ::= id ( Argumentos )
    41: lambda h: [h[0]],                                   # SentenciaBloque ::= Sentencia
    42: lambda h: h[0],                                     # SentenciaBloque ::= Bloque
    43: lambda h: h[1],                                     # Expresion ::= ( Expresion )
    44: lambda h: UnOp(h[0], h[1]),                         # Expresion ::= opSuma Expresion
    45: lambda h: UnOp(h[0], h[1]),                         # Expresion ::= opNot Expresion
    46: lambda h: BinOp(h[1], h[0], h[2]),                  # Expresion ::= Expresion opMul Expresion
    47: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opSuma
    48: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opRelac
    49: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opIgualdad
    50: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opAnd
    51: lambda h: BinOp(h[1], h[0], h[2]),                  # ... opOr
    52: lambda h: h[0],                                     # Expresion ::= Termino
}


def construir(numero_regla, hijos):
    """Valor del no terminal que se acaba de reducir por la regla dada."""
    return ACCIONES[numero_regla](hijos)


# ------------------------------------------------------- impresion
def _t(n):
    """Texto ' : tipo' si el nodo ya fue anotado por el semantico."""
    tipo = getattr(n, "tipo", None)
    return f" : {tipo}" if tipo else ""


def _bloque(lista, nivel, out):
    for s in lista:
        _lineas(s, nivel, out)


def _lineas(n, nivel, out):
    sp = "  " * nivel
    if isinstance(n, Programa):
        out.append(f"{sp}Programa")
        _bloque(n.definiciones, nivel + 1, out)
    elif isinstance(n, DefVar):
        out.append(f"{sp}DefVar {n.tipo} " + ", ".join(t.lexema for t in n.nombres))
    elif isinstance(n, DefFunc):
        ps = ", ".join(f"{p.tipo} {p.nombre.lexema}" for p in n.params)
        out.append(f"{sp}DefFunc {n.tipo} {n.nombre.lexema}({ps})")
        _bloque(n.cuerpo, nivel + 1, out)
    elif isinstance(n, Asignacion):
        out.append(f"{sp}Asignacion {n.nombre.lexema} =")
        _lineas(n.expr, nivel + 1, out)
    elif isinstance(n, If):
        out.append(f"{sp}If")
        out.append(f"{sp}  condicion:")
        _lineas(n.cond, nivel + 2, out)
        out.append(f"{sp}  entonces:")
        _bloque(n.entonces, nivel + 2, out)
        if n.sino is not None:
            out.append(f"{sp}  sino:")
            _bloque(n.sino, nivel + 2, out)
    elif isinstance(n, While):
        out.append(f"{sp}While")
        out.append(f"{sp}  condicion:")
        _lineas(n.cond, nivel + 2, out)
        out.append(f"{sp}  cuerpo:")
        _bloque(n.cuerpo, nivel + 2, out)
    elif isinstance(n, Return):
        out.append(f"{sp}Return")
        if n.expr is not None:
            _lineas(n.expr, nivel + 1, out)
    elif isinstance(n, Llamada):
        out.append(f"{sp}Llamada {n.nombre.lexema}{_t(n)}")
        _bloque(n.args, nivel + 1, out)
    elif isinstance(n, Var):
        out.append(f"{sp}Var {n.token.lexema}{_t(n)}")
    elif isinstance(n, Literal):
        out.append(f"{sp}Literal {n.token.lexema} : {n.tipo}")
    elif isinstance(n, BinOp):
        out.append(f"{sp}BinOp {n.op.lexema}{_t(n)}")
        _lineas(n.izq, nivel + 1, out)
        _lineas(n.der, nivel + 1, out)
    elif isinstance(n, UnOp):
        out.append(f"{sp}UnOp {n.op.lexema}{_t(n)}")
        _lineas(n.expr, nivel + 1, out)
    else:
        out.append(f"{sp}{n!r}")


def imprimir(raiz):
    """Texto del arbol, un nodo por renglon, con sangria por nivel."""
    out = []
    _lineas(raiz, 0, out)
    return "\n".join(out)
```
</details>

### `src/semantico.py`: el analizador semántico

<details>
<summary>Ver <code>src/semantico.py</code></summary>

```python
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
```
</details>

### `src/codegen.py`: el generador de código

<details>
<summary>Ver <code>src/codegen.py</code></summary>

```python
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
```
</details>

### `src/vm.py`: la máquina virtual

<details>
<summary>Ver <code>src/vm.py</code></summary>

```python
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
```
</details>

## 7. Manejo de errores

### Errores léxicos (el análisis continúa)

| Situación | Mensaje | Recuperación |
|---|---|---|
| Carácter fuera del alfabeto (`@`, `#`, ...) | `caracter no reconocido '@'` | Se descarta el carácter. |
| Real mal formado (`3.`) | `real mal formado '3.'` | Se entrega el entero `3` y se descarta el punto. |
| Cadena sin cerrar | `cadena sin cerrar` | Se entrega la cadena hasta el fin de línea. |
| Comentario `/*` sin cerrar | `comentario '/*' sin cerrar` | Se ignora hasta el fin del archivo. |

### Errores sintácticos (el análisis se detiene)

Se reporta el primer error con su línea y columna, el token que no se esperaba y la lista de lo que sí se esperaba (máximo 8 símbolos). Si el token es `$`, el mensaje es `fin de archivo inesperado`. Se decidió detenerse en el primer error porque seguir con una tabla LR sin recuperación genera cascadas de mensajes que confunden. Después del error se termina de leer el archivo con el léxico para no dejar sin reportar los errores léxicos que vengan más adelante.

### Errores semánticos (se reportan todos)

| Situación | Mensaje (resumido) |
|---|---|
| Variable o función sin declarar | `la variable 'b' no esta declarada` |
| Nombre repetido en el mismo ámbito | `'x' ya esta declarado en el ambito global` |
| Tipos incompatibles | `no se puede asignar un valor float a 'a' de tipo int` |
| Operador mal aplicado | `el operador '+' no se puede aplicar a string y int` |
| Llamada incorrecta | `la funcion 'doble' espera 1 argumento(s) y recibio 2` |
| Argumento de otro tipo | `argumento 1 de 'doble': se esperaba int y se encontro string` |
| `void` usado como valor | `la funcion 'aviso' es void y no regresa ningun valor` |
| `return` incorrecto | `la funcion 'main' debe regresar un valor int` |
| Condición de otro tipo | `la condicion de if debe ser int o bool, no string` |
| División entre cero (constante) | `division entre cero` |

### Errores de ejecución

La máquina virtual avisa de `division entre cero`, `desbordamiento de pila (recursion demasiado profunda)` y `se excedio el limite de pasos (posible ciclo infinito)`; el programa termina con código de salida 3.

Más detalle en [`docs/diseno.md`](docs/diseno.md).

## 8. Personalizar

**Cambiar los números de los tokens** (si el profesor los modifica): reemplaza `gramatica/compilador.inf` y `gramatica/compilador.lr`. El código usa los nombres, no los números. Si falta algún nombre que el léxico necesita, el programa avisa al arrancar.

**Cambiar qué palabra es qué token:** edita `src/tokens.py`. Por ejemplo, para que `char` sea un tipo, agrégalo a `TIPOS_RESERVADOS` (y ajusta `semantico.py` y `codegen.py` si quieres darle comportamiento propio).

**Cambiar el lenguaje destino:** toda la generación de código está en `src/codegen.py`; el árbol anotado que recibe no depende de la máquina de pila. Para generar otro ensamblador (por ejemplo x86) se reemplaza ese módulo, y `vm.py` deja de usarse.

**Probar con otra gramática:**

```bash
python src/main.py programa.txt --gramatica mi_gramatica/
```

Ojo: `arbol.py` asume la numeración de reglas de esta gramática (R1 a R52). Con otra gramática hay que actualizar la tabla `ACCIONES`.

## 9. Pruebas

```bash
python -m unittest discover -s tests -v
```

`tests/test_ejemplos.py` tiene 20 pruebas: que los ejemplos válidos compilen; que cada error se reporte en la línea y columna correctas; que el árbol respete precedencia y asociatividad; los errores semánticos; y que el código generado, al ejecutarse, imprima lo esperado (división entera, cortocircuito, conversión `int → float`, errores de ejecución).

## 10. Estructura del repositorio

```
mini-compilador/
├── README.md
├── src/
│   ├── main.py          línea de comandos
│   ├── compilador.py    une las etapas
│   ├── lexico.py        etapa 1: analizador léxico
│   ├── sintactico.py    etapa 2: parser LR(1)
│   ├── arbol.py         etapa 2: árbol sintáctico
│   ├── semantico.py     etapa 3: analizador semántico
│   ├── codegen.py       etapa 4: generador de código
│   ├── vm.py            etapa 4: máquina virtual
│   ├── pila.py          pila de objetos
│   ├── gramatica.py     carga de .inf y .lr
│   ├── tokens.py        tokens y palabras reservadas
│   └── errores.py       clase de los errores
├── gramatica/
│   ├── compilador.inf   terminales y texto de las reglas
│   └── compilador.lr    tabla LR(1)
├── ejemplos/            programas de prueba (válidos y con errores)
│   └── salidas/         salida de cada ejemplo (.out), código generado (.asm) y ejecución
├── tests/               pruebas automáticas
├── docs/diseno.md       diseño y manejo de errores
└── practicas/           código de las prácticas anteriores
```

## 11. Prácticas previas

La carpeta `practicas/` conserva el código de las etapas anteriores, que son la base de `src/`:

| Archivo | Qué es |
|---|---|
| `lexico/MiniLexico.py` | Léxico del Módulo 1: identificadores y reales con un autómata de estados. |
| `lexico/Analizador_lexico.py` | Léxico ampliado con operadores, puntuación y palabras reservadas, con la tabla de tipos editable. |
| `lexico/Analizador_lexico_Entrega.py` | Versión de entrega del autómata (Id, Entero, Real). |
| `sintactico/Analizador_sintactico_C.py` | Ejercicios `E → id + id` y `E → id + E \| id` con tablas LR escritas a mano y pila de objetos. |
| `sintactico/Analizador_sintactico_Ob.py` | Pila de objetos (`Terminal`, `NoTerminal`, `Estado`). |

Cada uno se ejecuta por separado, por ejemplo `python practicas/sintactico/Analizador_sintactico_C.py`.

## 12. Limitaciones

- El código se genera para una **máquina de pila propia** (con su máquina virtual), no para un procesador real. Es una decisión de diseño: es portable y se puede ejecutar y comprobar en cualquier computadora. El generador está aislado en `codegen.py` para poder cambiarlo.
- Reporta solo el primer error sintáctico.
- Las funciones predefinidas son solo `imprime`; no hay lectura de datos del teclado.
- No hay arreglos, apuntadores, `for`, `break` ni estructuras: la gramática del curso no los incluye.
- No se verifica que una función no `void` regrese un valor en **todos** sus caminos; si el flujo llega al final, regresa 0.
