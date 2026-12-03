from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from clasificador.__main__ import main
from clasificador.flujo import procesar
from clasificador.lectura import leer_solicitudes
from clasificador.modelos import Solicitud
from clasificador.reglas import clasificar_con_reglas
from clasificador.reporte import generar_reporte

DATOS = Path(__file__).resolve().parent.parent / "data" / "solicitudes.csv"


def solicitud(mensaje: str, asunto: str = "Hola") -> Solicitud:
    return Solicitud("T-1", "2026-01-01", asunto, mensaje)


class ClienteFalso:
    """Imita al cliente de OpenAI: las pruebas no usan red ni clave."""

    def __init__(self, contenido: str):
        self.llamadas = 0
        self.contenido = contenido
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._crear))

    def _crear(self, **_):
        self.llamadas += 1
        mensaje = SimpleNamespace(content=self.contenido)
        return SimpleNamespace(choices=[SimpleNamespace(message=mensaje)])


@pytest.mark.parametrize(
    "mensaje, categoria",
    [
        ("Necesito mi factura", "facturacion"),
        ("Aparece un ERROR en la pantalla", "soporte"),
        ("Quiero una cotización", "ventas"),
        ("Tengo una queja", "queja"),
    ],
)
def test_categorias(mensaje, categoria):
    resultado = clasificar_con_reglas(solicitud(mensaje))
    assert (resultado.categoria, resultado.metodo) == (categoria, "reglas")


def test_no_confunde_partes_de_palabras():
    assert clasificar_con_reglas(solicitud("Visitamos la planta")).metodo == "revision"


def test_empate_va_a_revision():
    resultado = clasificar_con_reglas(solicitud("Hice el pago y no tengo acceso"))
    assert resultado.metodo == "revision"
    assert "empate" in resultado.nota
    assert resultado.prioridad == "media"


def test_urgente_sube_prioridad():
    assert clasificar_con_reglas(solicitud("Urgente, necesito mi factura")).prioridad == "alta"


def test_ia_solo_se_usa_en_casos_dudosos():
    cliente = ClienteFalso(json.dumps({"categoria": "soporte", "prioridad": "alta"}))
    resultados = procesar([solicitud("Mi factura"), solicitud("Ayuda por favor")], cliente)
    assert cliente.llamadas == 1
    assert [r.metodo for r in resultados] == ["reglas", "ia"]


@pytest.mark.parametrize(
    "contenido",
    ["no es json", '{"categoria": "inventada", "prioridad": "alta"}', "{}", None],
)
def test_respuesta_mala_de_la_ia_queda_para_revision(contenido):
    resultado = procesar([solicitud("Ayuda por favor")], ClienteFalso(contenido))[0]
    assert (resultado.categoria, resultado.metodo) == ("otro", "revision")
    assert "la IA falló" in resultado.nota


def test_datos_de_ejemplo():
    resultados = procesar(leer_solicitudes(DATOS))
    assert len(resultados) == 10
    assert [r.solicitud.id for r in resultados if r.metodo == "revision"] == [
        "S-005",
        "S-009",
        "S-010",
    ]


def test_csv_sin_columnas(tmp_path):
    ruta = tmp_path / "malo.csv"
    ruta.write_text("id,asunto\n1,hola\n", encoding="utf-8")
    with pytest.raises(ValueError, match="fecha, mensaje"):
        leer_solicitudes(ruta)


def test_reporte_no_se_rompe_con_texto_raro():
    reporte = generar_reporte(procesar([solicitud("factura", asunto="a | <b>\nc")]))
    assert "a \\| &lt;b> c" in reporte


def test_linea_de_comandos(tmp_path):
    salida = tmp_path / "reporte.md"
    assert main([str(DATOS), "-o", str(salida)]) == 0
    assert "Total: **10**" in salida.read_text(encoding="utf-8")


def test_ia_sin_clave_avisa(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert main([str(DATOS), "--ia", "-o", str(tmp_path / "r.md")]) == 1
    assert "OPENAI_API_KEY" in capsys.readouterr().err


def test_reporte_de_ejemplo_esta_al_dia():
    ejemplo = DATOS.parent.parent / "ejemplos" / "reporte.md"
    assert ejemplo.read_text(encoding="utf-8") == generar_reporte(procesar(leer_solicitudes(DATOS)))
