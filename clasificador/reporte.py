from __future__ import annotations

from collections import Counter

from .modelos import CATEGORIAS, PRIORIDADES, Resultado


def _celda(texto: str) -> str:
    """Evita que el texto del cliente rompa la tabla o meta HTML en el reporte."""
    texto = " ".join(texto.split())
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|")


def _tabla(encabezados: list[str], filas: list[list[str]]) -> list[str]:
    lineas = [
        "| " + " | ".join(encabezados) + " |",
        "|" + " --- |" * len(encabezados),
    ]
    lineas += ["| " + " | ".join(_celda(str(v)) for v in fila) + " |" for fila in filas]
    return lineas


def generar_reporte(resultados: list[Resultado]) -> str:
    por_categoria = Counter(r.categoria for r in resultados)
    por_prioridad = Counter(r.prioridad for r in resultados)
    por_metodo = Counter(r.metodo for r in resultados)

    lineas = [
        "# Reporte de solicitudes",
        "",
        f"Total: **{len(resultados)}** · "
        f"Por reglas: {por_metodo['reglas']} · "
        f"Por IA: {por_metodo['ia']} · "
        f"Para revisar: {por_metodo['revision']}",
        "",
        "## Por categoría",
        "",
        *_tabla(["Categoría", "Cantidad"], [[c, por_categoria[c]] for c in CATEGORIAS]),
        "",
        "## Por prioridad",
        "",
        *_tabla(["Prioridad", "Cantidad"], [[p, por_prioridad[p]] for p in PRIORIDADES]),
        "",
        "## Detalle (primero lo urgente)",
        "",
    ]
    ordenados = sorted(resultados, key=lambda r: PRIORIDADES.index(r.prioridad))
    lineas += _tabla(
        ["ID", "Asunto", "Categoría", "Prioridad", "Método"],
        [[r.solicitud.id, r.solicitud.asunto, r.categoria, r.prioridad, r.metodo] for r in ordenados],
    )

    pendientes = [r for r in ordenados if r.metodo == "revision"]
    if pendientes:
        lineas += ["", "## Para revisar a mano", ""]
        lineas += _tabla(
            ["ID", "Asunto", "Motivo"],
            [[r.solicitud.id, r.solicitud.asunto, r.nota] for r in pendientes],
        )
    return "\n".join(lineas) + "\n"
