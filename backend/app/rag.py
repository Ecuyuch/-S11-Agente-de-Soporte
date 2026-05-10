from pathlib import Path
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from app.config import VECTORSTORE_DIR, EMBEDDING_MODEL

_retriever_cache = None


def get_retriever():
    global _retriever_cache
    if _retriever_cache is not None:
        return _retriever_cache

    if not Path(VECTORSTORE_DIR).exists():
        raise RuntimeError(
            "No existe la base vectorial. Ejecuta primero: python -m app.ingest"
        )
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = FAISS.load_local(
        str(VECTORSTORE_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )
    _retriever_cache = vectorstore.as_retriever(search_kwargs={"k": 4})
    return _retriever_cache


def format_docs(docs):
    return "\n\n".join(
        f"Fuente: {doc.metadata.get('source', 'desconocida')}\nContenido: {doc.page_content}"
        for doc in docs
    )
