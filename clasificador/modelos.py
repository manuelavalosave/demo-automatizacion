from __future__ import annotations

from dataclasses import dataclass

CATEGORIAS = ("facturacion", "soporte", "ventas", "queja", "otro")
PRIORIDADES = ("alta", "media", "baja")


@dataclass(frozen=True)
class Solicitud:
    id: str
    fecha: str
    asunto: str
    mensaje: str

    @property
    def texto(self) -> str:
        return f"{self.asunto}. {self.mensaje}"


@dataclass(frozen=True)
class Resultado:
    solicitud: Solicitud
    categoria: str
    prioridad: str
    metodo: str  # "reglas", "ia" o "revision"
    nota: str = ""
