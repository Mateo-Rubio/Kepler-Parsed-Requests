"""Ejemplos de desacuerdo entre la lectura humana y cada extractor (KDF y Request Parser).

Genera ``ejemplos_errores.csv`` con dos textos por categoría y por extractor en los
que la etiqueta del extractor no coincide con la humana. Solo se consideran textos
con etiqueta humana (se excluyen los anotados como NA), y cada texto se toma una
sola vez aunque aparezca repetido en la muestra.

Uso:
    python ejemplos_errores.py [--por-categoria N] [--semilla S] [--salida RUTA]
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

from evaluacion_comun import (
    CATEGORIAS,
    DIR_MUESTRA,
    NOMBRE_CATEGORIA,
    EXTRACTORES,
    RUTA_ANOTACION,
    SIN_ETIQUETA,
    cargar_registros,
    configurar_salida,
)

RUTA_SALIDA = DIR_MUESTRA / "ejemplos_errores.csv"
COLUMNAS = ("parser", "categoria", "prompt", "clasificacion_humana", "clasificacion_parser")


def argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--por-categoria", type=int, default=2,
                        help="Ejemplos por categoría y parser (por defecto 2).")
    parser.add_argument("--semilla", type=int, default=42,
                        help="Semilla para elegir los ejemplos (por defecto 42).")
    parser.add_argument("--salida", type=Path, default=RUTA_SALIDA,
                        help=f"CSV de salida (por defecto {RUTA_SALIDA.name}).")
    return parser.parse_args()


def cargar_textos() -> dict[int, str]:
    with RUTA_ANOTACION.open(encoding="utf-8-sig", newline="") as fh:
        return {int(fila["id"]): fila["texto"].strip() for fila in csv.DictReader(fh)}


def main() -> None:
    configurar_salida()
    args = argumentos()
    registros = cargar_registros(por_texto=True)
    textos = cargar_textos()
    azar = random.Random(args.semilla)

    filas: list[dict[str, str]] = []
    for modelo in EXTRACTORES:
        for categoria in CATEGORIAS:
            errores = [
                r for r in registros
                if r.humano[categoria] != SIN_ETIQUETA
                and r.extractores[modelo][categoria] != r.humano[categoria]
            ]
            elegidos = azar.sample(errores, min(args.por_categoria, len(errores)))
            if len(elegidos) < args.por_categoria:
                print(f"Aviso: {modelo} / {NOMBRE_CATEGORIA[categoria]} solo tiene "
                      f"{len(elegidos)} desacuerdo(s).")
            for r in sorted(elegidos, key=lambda r: r.id_anotacion):
                filas.append({
                    "parser": modelo,
                    "categoria": NOMBRE_CATEGORIA[categoria],
                    "prompt": textos[r.id_anotacion],
                    "clasificacion_humana": r.humano[categoria],
                    "clasificacion_parser": r.extractores[modelo][categoria],
                })

    # utf-8-sig para que Excel reconozca las tildes.
    with args.salida.open("w", encoding="utf-8-sig", newline="") as fh:
        escritor = csv.DictWriter(fh, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"{len(filas)} ejemplos guardados en {args.salida}")


if __name__ == "__main__":
    main()
