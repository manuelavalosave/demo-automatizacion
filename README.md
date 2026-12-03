# Demo de automatización: clasificador de solicitudes

Una automatización pequeña en Python: lee solicitudes de clientes, las clasifica, les pone prioridad y genera un reporte.

La idea central: **reglas primero, IA solo cuando hace falta**. Lo claro se resuelve gratis y siempre igual; lo dudoso puede pasar por OpenAI API o quedar para una persona.

> Es un proyecto de demostración. Todos los datos son inventados.

## Cómo funciona

```mermaid
flowchart LR
    A[CSV de solicitudes] --> B{¿Las reglas<br>están seguras?}
    B -- Sí --> E[Reporte en Markdown]
    B -- No --> C{¿Opción --ia?}
    C -- No --> D[Revisión manual]
    C -- Sí --> F[OpenAI API]
    F -- Respuesta válida --> E
    F -- Falla --> D
    D --> E
```

- **Categorías:** facturación, soporte, ventas, queja y otro.
- **Prioridad:** alta, media o baja.
- **Sin adivinar:** si no hay palabras conocidas o hay empate, la solicitud se marca para revisión.
- **IA con control:** la respuesta del modelo se valida; si no sirve o la llamada falla, el flujo sigue y la solicitud queda para revisión.

## Probarlo

Necesitas Python 3.9 o más nuevo. Sin `--ia` no hace falta instalar nada ni tener una clave.

```bash
python -m clasificador data/solicitudes.csv -o reporte.md
```

Mira un resultado en [ejemplos/reporte.md](ejemplos/reporte.md).

### Con IA (opcional)

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="tu-clave"      # PowerShell: $env:OPENAI_API_KEY="tu-clave"
python -m clasificador data/solicitudes.csv --ia -o reporte.md
```

El modelo se puede cambiar con la variable `OPENAI_MODEL`. Con `--ia`, el asunto y el mensaje de cada caso dudoso se envían a OpenAI y la llamada puede tener costo. No guardes la clave en el repositorio.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

Las pruebas usan un cliente falso en lugar de OpenAI: no necesitan red ni clave.

## Estructura

| Archivo | Qué hace |
| --- | --- |
| `clasificador/lectura.py` | Lee y valida el CSV |
| `clasificador/reglas.py` | Clasifica por palabras clave |
| `clasificador/ia.py` | Paso opcional con OpenAI API |
| `clasificador/flujo.py` | Une reglas e IA |
| `clasificador/reporte.py` | Genera el Markdown |

## Límites

Las reglas son una lista corta de palabras en español: no entienden negaciones ni ironía. Para un caso real habría que ajustarlas con ejemplos propios y medir cuántas acierta.

## Autor

Manuel Avalos · AI Automation Engineer · [manuelavalos.dev](https://manuelavalos.dev)

> *In English:* a small demo that classifies customer requests with rules first and OpenAI API only for unclear cases. All sample data is fictional.
