from __future__ import annotations

import os

import requests
import streamlit as st


API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
INDEX_TIMEOUT = int(os.getenv("INDEX_TIMEOUT_SECONDS", "1200"))

st.set_page_config(page_title="Tutor Inteligente IA", page_icon="AI", layout="wide")

st.title("Tutor Inteligente de Inteligencia Artificial")
st.caption("MVP RAG local con Ollama (llama3.1) + ChromaDB")

with st.sidebar:
    st.subheader("Configuracion")
    top_k = st.slider("Top-K", min_value=1, max_value=10, value=4)
    recreate = st.checkbox("Recrear indice al indexar", value=False)
    st.caption("La indexacion local puede tardar varios minutos, segun el tamano del PDF.")

    if st.button("Indexar documentos"):
        try:
            with st.spinner("Indexando documentos... Esto puede tardar unos minutos."):
                resp = requests.post(
                    f"{API_BASE}/index",
                    json={"recreate": recreate},
                    timeout=INDEX_TIMEOUT,
                )
            resp.raise_for_status()
            data = resp.json()
            st.success(f"Indexacion completada. Chunks: {data['chunks_indexed']}")
            if data.get("failed_documents"):
                st.warning("Documentos con fallo:")
                for item in data["failed_documents"]:
                    st.write(f"- {item}")
        except Exception as exc:
            st.error(f"No se pudo indexar: {exc}")

query = st.text_area(
    "Escribe tu pregunta",
    placeholder="Ejemplo: Explica la regla de resolucion en logica de predicados.",
    height=120,
)

if st.button("Preguntar", type="primary"):
    if not query.strip():
        st.warning("Debes ingresar una pregunta.")
    else:
        try:
            resp = requests.post(
                f"{API_BASE}/ask",
                json={"query": query, "top_k": top_k},
                timeout=120,
            )
            resp.raise_for_status()
            data = resp.json()
            st.subheader("Respuesta")
            st.write(data["answer"])

            if data.get("insufficient_evidence"):
                st.info("La respuesta se marco con evidencia insuficiente.")

            st.subheader("Fuentes")
            for source in data.get("sources", []):
                st.write(f"- `{source['source_file']}` ({source['chunk_id']})")
        except Exception as exc:
            st.error(f"Error consultando al tutor: {exc}")
