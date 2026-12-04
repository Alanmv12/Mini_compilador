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

