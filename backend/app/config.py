import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
VECTORSTORE_DIR = BASE_DIR / "backend" / "vectorstore" / "faiss_index"

load_dotenv(BASE_DIR / ".env")

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

# --- Validación temprana de API keys ---
if LLM_PROVIDER == "groq" and not GROQ_API_KEY:
    raise RuntimeError(
        "⚠️  GROQ_API_KEY está vacía en el archivo .env. "
        "Obtén tu clave en https://console.groq.com/keys y agrégala al archivo .env"
    )
if LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
    raise RuntimeError(
        "⚠️  OPENAI_API_KEY está vacía en el archivo .env. "
        "Obtén tu clave en https://platform.openai.com/api-keys y agrégala al archivo .env"
    )
