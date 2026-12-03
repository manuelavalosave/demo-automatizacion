from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .flujo import procesar
from .ia import crear_cliente
from .lectura import leer_solicitudes
from .reporte import generar_reporte


def main(argumentos: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="clasificador", description="Clasifica solicitudes y genera un reporte."
    )
    parser.add_argument("entrada", help="CSV con id, fecha, asunto, mensaje")
    parser.add_argument("-o", "--salida", default="reporte.md", help="archivo del reporte")
    parser.add_argument("--ia", action="store_true", help="usar OpenAI API en los casos dudosos")
    opciones = parser.parse_args(argumentos)

    try:
        solicitudes = leer_solicitudes(opciones.entrada)
        cliente = crear_cliente() if opciones.ia else None
        reporte = generar_reporte(procesar(solicitudes, cliente))
        Path(opciones.salida).write_text(reporte, encoding="utf-8")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"{len(solicitudes)} solicitudes procesadas. Reporte: {opciones.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
