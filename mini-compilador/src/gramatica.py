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
