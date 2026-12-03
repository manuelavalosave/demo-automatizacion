from __future__ import annotations

import re
import unicodedata

from .modelos import Resultado, Solicitud

# Cada palabra es un inicio de palabra: "factura" también encuentra "facturas".
PALABRAS = {
    "facturacion": ("factura", "cobro", "cobraron", "pago", "reembolso", "recibo"),
    "soporte": ("error", "falla", "no funciona", "no puedo", "contrasena", "acceso"),
    "ventas": ("cotizacion", "cotizar", "precio", "plan", "comprar", "demostracion"),
    "queja": ("queja", "molesto", "molesta", "mal servicio", "pesimo", "inconforme"),
}
URGENTES = ("urgente", "hoy mismo", "lo antes posible", "no funciona", "detenido")


def normalizar(texto: str) -> str:
    """Minúsculas y sin acentos, para comparar sin sorpresas."""
    sin_marcas = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in sin_marcas if not unicodedata.combining(c))


def contiene(texto: str, palabra: str) -> bool:
    # "plan" no debe encontrarse dentro de "planta": se exige fin de palabra,
    # permitiendo solo el plural.
    return re.search(rf"\b{re.escape(palabra)}(s|es)?\b", texto) is not None


def prioridad_de(texto: str, categoria: str) -> str:
    limpio = normalizar(texto)
    if any(contiene(limpio, p) for p in URGENTES):
        return "alta"
    if categoria in ("queja", "soporte", "facturacion"):
        return "media"
    return "baja"


def clasificar_con_reglas(solicitud: Solicitud) -> Resultado:
    """Gana la categoría con más coincidencias.

    Sin coincidencias, o con empate, no se adivina: queda para revisión.
    """
    limpio = normalizar(solicitud.texto)
    puntos = {
        categoria: sum(contiene(limpio, p) for p in palabras)
        for categoria, palabras in PALABRAS.items()
    }
    mejor = max(puntos.values())
    ganadoras = [c for c, n in puntos.items() if n == mejor]

    if mejor == 0 or len(ganadoras) > 1:
        nota = "sin palabras conocidas" if mejor == 0 else "empate: " + ", ".join(ganadoras)
        # Un empate sí habla de un problema conocido: hereda su prioridad.
        base = ganadoras[0] if mejor else "otro"
        return Resultado(solicitud, "otro", prioridad_de(solicitud.texto, base), "revision", nota)

    categoria = ganadoras[0]
    return Resultado(solicitud, categoria, prioridad_de(solicitud.texto, categoria), "reglas")
