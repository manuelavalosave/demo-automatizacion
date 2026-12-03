from __future__ import annotations

from .ia import clasificar_con_ia
from .modelos import Resultado, Solicitud
from .reglas import clasificar_con_reglas


def procesar(solicitudes: list[Solicitud], cliente_ia=None) -> list[Resultado]:
    """Aplica las reglas y, si hay cliente, usa la IA solo en los casos dudosos."""
    resultados = []
    for solicitud in solicitudes:
        resultado = clasificar_con_reglas(solicitud)
        if cliente_ia is not None and resultado.metodo == "revision":
            resultado = clasificar_con_ia(resultado, cliente_ia)
        resultados.append(resultado)
    return resultados
