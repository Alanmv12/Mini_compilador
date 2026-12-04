; Codigo generado por mini-compilador (maquina de pila)
.entry main

.func factorial 1 2
    PUSH 1
    STOREL 1
L1:
    LOADL 0
    PUSH 1
    GT
    JZ L2
    LOADL 1
    LOADL 0
    MUL
    STOREL 1
    LOADL 0
    PUSH 1
    SUB
    STOREL 0
    JMP L1
L2:
    LOADL 1
    RET
    PUSH 0
    RET
.endfunc

.func max 2 2
    LOADL 0
    LOADL 1
    GT
    JZ L3
    LOADL 0
    RET
    JMP L4
L3:
    LOADL 1
    RET
L4:
    PUSH 0
    RET
.endfunc

.func main 0 2
    PUSH 5
    CALL factorial 1
    STOREL 0
    LOADL 0
    PUSH 100
    CALL max 2
    STOREL 1
    LOADL 0
    LOADL 1
    NE
    JZ L5
    PUSH 1
    RET
L5:
    PUSH "factorial(5) ="
    LOADL 0
    PUSH "max ="
    LOADL 1
    PRINT 4
    PUSH "listo"
    LOADL 0
    ITOF
    PUSH 1.5
    ADD
    PRINT 2
    PUSH 0
    RET
    PUSH 0
    RET
.endfunc

