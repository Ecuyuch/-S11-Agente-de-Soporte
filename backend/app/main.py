from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from app.agent import agent_app
from app.models import ChatRequest, ChatResponse, SourceItem
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
FRONTEND_DIR = BASE_DIR / "frontend" / "static"

app = FastAPI(title="Agente de Soporte Web RAG")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")

@app.get("/")
def root():
    return {"mensaje": "API del Agente de Soporte RAG funcionando correctamente"}

@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        result = agent_app.invoke({
            "question": req.message,
            "session_id": req.session_id or "default",
            "history": [],
            "docs": [],
            "context": "",
            "tool_result": None,
            "used_tool": None,
            "answer": ""
        })
    except Exception as e:
        error_msg = str(e)
        if "APIConnectionError" in type(e).__name__ or "Connection error" in error_msg:
            return JSONResponse(
                status_code=503,
                content={"detail": "No se pudo conectar con el proveedor de LLM. Verifica tu API key y conexión a internet."}
            )
        return JSONResponse(
            status_code=500,
            content={"detail": f"Error interno: {error_msg}"}
        )

    sources = []
    for doc in result.get("docs", []):
        sources.append(SourceItem(
            source=doc.metadata.get("source", "desconocida"),
            preview=doc.page_content[:180]
        ))

    return ChatResponse(
        answer=result.get("answer", "No se pudo generar una respuesta."),
        session_id=req.session_id or "default",
        used_tool=result.get("used_tool"),
        sources=sources
    )

