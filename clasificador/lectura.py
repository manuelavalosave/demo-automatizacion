from __future__ import annotations

import csv
from pathlib import Path

from .modelos import Solicitud

COLUMNAS = ("id", "fecha", "asunto", "mensaje")


def leer_solicitudes(ruta: str | Path) -> list[Solicitud]:
    """Lee un CSV en UTF-8 con las columnas id, fecha, asunto y mensaje."""
    # utf-8-sig también acepta archivos guardados desde Excel.
    with open(ruta, encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        faltan = [c for c in COLUMNAS if c not in (lector.fieldnames or [])]
        if faltan:
            raise ValueError(f"Faltan columnas en el CSV: {', '.join(faltan)}")
        return [
            Solicitud(**{c: (fila[c] or "").strip() for c in COLUMNAS})
            for fila in lector
        ]
