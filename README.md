# Ejercicio-Parcial-IA

Proyecto de un tutor inteligente para el curso de Inteligencia Artificial que usa recuperación de información aumentada (RAG) sobre documentos de curso locales.

## Descripción

Este proyecto implementa un MVP de un asistente de estudio que:

- carga documentos de curso desde `Desarrollo de Proyecto/data/sources`
- extrae y divide el texto en fragmentos con solapamiento
- crea vectores de embeddings locales usando Ollama (`llama3.1`)
- guarda los vectores en una base de datos local ChromaDB
- responde preguntas consultando el índice y generando respuestas con un modelo de lenguaje local

## Arquitectura

El código sigue una arquitectura limpia / hexagonal:

- `src/domain`: entidades y puertos abstractos
- `src/application`: casos de uso de indexación y consulta
- `src/infrastructure`: implementaciones de carga de documentos, chunking, vector store y cliente LLM
- `src/interfaces`: API REST con FastAPI
- `frontend`: interfaz de usuario Streamlit

## Características principales

- Indexación local de documentos PDF y texto plano
- Recuperación de fragmentos relevantes con ChromaDB
- Generación de respuestas mediante Ollama local
- API REST para indexar y preguntar
- Interfaz visual con Streamlit

## Requisitos

- Python 3.11+
- Ollama ejecutándose localmente (`ollama serve`)
- Dependencias de Python en `Desarrollo de Proyecto/requirements.txt`

## Instalación

```bash
cd "Desarrollo de Proyecto"
pip install -r requirements.txt
cp .env.example .env
```

Ajusta variables de configuración en `.env` si es necesario.

## Uso

### 1. Indexar documentos

Coloca los archivos del curso en `Desarrollo de Proyecto/data/sources/`.

```bash
cd "Desarrollo de Proyecto"
python -m src.indexer --recreate
```

### 2. Consultar desde la terminal

```bash
cd "Desarrollo de Proyecto"
python -m src.retriever --query "Explica la diferencia entre logica proposicional y de predicados"
```

### 3. Ejecutar el backend FastAPI

```bash
cd "Desarrollo de Proyecto"
uvicorn src.interfaces.api:app --reload
```

Endpoints principales:

- `GET /health`
- `POST /index`
- `POST /ask`

### 4. Ejecutar la interfaz Streamlit

```bash
cd "Desarrollo de Proyecto"
streamlit run frontend/streamlit_app.py
```

La interfaz usa por defecto `http://localhost:8000` como backend.

## Notas

- El proyecto usa Ollama local como proveedor de embeddings y generación de texto.
- En el código hay referencias comentadas a OpenAI para usos alternativos.
- Si no hay fuentes suficientes o la puntuación de recuperación es baja, el sistema devuelve un mensaje de evidencia insuficiente.
