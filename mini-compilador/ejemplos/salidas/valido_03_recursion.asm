; Codigo generado por mini-compilador (maquina de pila)
.global llamadas int
.entry main

.func fib 1 1
    LOADG llamadas
    PUSH 1
    ADD
    STOREG llamadas
    LOADL 0
    PUSH 2
    LT
    JZ L1
    LOADL 0
    RET
L1:
    LOADL 0
    PUSH 1
    SUB
    CALL fib 1
    LOADL 0
    PUSH 2
    SUB
    CALL fib 1
    ADD
    RET
    PUSH 0
    RET
.endfunc

.func promedio 2 2
    LOADL 0
    LOADL 1
    ADD
    ITOF
    PUSH 2.0
    DIVF
    RET
    PUSH 0
    RET
.endfunc

.func clasifica 1 1
    LOADL 0
    PUSH 0
    LT
    JNZ L2
    LOADL 0
    PUSH 100
    GT
    JNZ L2
    PUSH 0
    JMP L3
L2:
    PUSH 1
L3:
    JZ L4
    PUSH 1
    NEG
    RET
    JMP L5
L4:
    LOADL 0
    PUSH 50
    GE
    JZ L6
    LOADL 0
    PUSH 75
    EQ
    NOT
    JZ L6
    PUSH 1
    JMP L7
L6:
    PUSH 0
L7:
    JZ L8
    PUSH 2
    RET
    JMP L9
L8:
    PUSH 1
    RET
L9:
L5:
    PUSH 0
    RET
.endfunc

.func saluda 1 1
    PUSH "Hola,"
    LOADL 0
    PRINT 2
    PUSH 0
    RET
.endfunc

.func main 0 3
    PUSH 1
    STOREL 0
    PUSH 0
    STOREL 1
L10:
    LOADL 0
    PUSH 10
    LE
    JZ L11
    LOADL 1
    LOADL 0
    ADD
    STOREL 1
    LOADL 0
    PUSH 1
    ADD
    STOREL 0
    JMP L10
L11:
    LOADL 1
    PUSH 4
    CALL promedio 2
    STOREL 2
    PUSH "mundo"
    CALL saluda 1
    POP
    PUSH "suma 1..10 ="
    LOADL 1
    PRINT 2
    PUSH "promedio ="
    LOADL 2
    PRINT 2
    PUSH "fib(10) ="
    PUSH 10
    CALL fib 1
    PUSH "con"
    LOADG llamadas
    PUSH "llamadas"
    PRINT 5
    PUSH "7 / 2 ="
    PUSH 7
    PUSH 2
    DIVI
    PUSH " 7 / 2.0 ="
    PUSH 7
    ITOF
    PUSH 2.0
    DIVF
    PRINT 4
    PUSH 5
    NEG
    CALL clasifica 1
    PUSH 60
    CALL clasifica 1
    PUSH 75
    CALL clasifica 1
    PUSH 10
    CALL clasifica 1
    PRINT 4
    PUSH 0
    RET
    PUSH 0
    RET
.endfunc

