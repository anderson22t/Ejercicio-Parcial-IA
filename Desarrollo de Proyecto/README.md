# Tutor Inteligente de IA - MVP RAG

Implementacion del MVP con arquitectura limpia (hexagonal) para responder preguntas del curso usando RAG.

## Tecnologias

- Python 3.11+
- Ollama local (`llama3.1`)
- ChromaDB (local)
- PyMuPDF (lectura PDF)
- FastAPI (backend)
- Streamlit (interfaz)

## Estructura

```
Desarrollo de Proyecto/
  data/
    sources/
    chroma_db/
  frontend/
    streamlit_app.py
  src/
    application/
    domain/
    infrastructure/
    interfaces/
    bootstrap.py
    config.py
    indexer.py
    retriever.py
```

## Configuracion

1. Crear entorno virtual.
2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Copiar `.env.example` como `.env` y verificar que Ollama este ejecutandose (`ollama serve`).
4. Agregar archivos del curso a `data/sources/` (`.pdf`, `.pl`, `.txt`).

Nota: La integracion con OpenAI se conserva comentada en el codigo para referencia.

## Ejecutar indexacion

```bash
python -m src.indexer --recreate
```

## Ejecutar consulta por CLI

```bash
python -m src.retriever --query "Explica la diferencia entre logica proposicional y de predicados"
```

## Ejecutar backend FastAPI

```bash
uvicorn src.interfaces.api:app --reload
```

Endpoints principales:

- `GET /health`
- `POST /index`
- `POST /ask`

## Ejecutar interfaz Streamlit

```bash
streamlit run frontend/streamlit_app.py
```

La interfaz consume el backend en `http://localhost:8000` por defecto.
