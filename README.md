# Agente de Soporte Web con RAG, LangChain y LangGraph

Proyecto académico: página simulada de una institución con un widget de chat embebido en la esquina inferior derecha. El agente responde preguntas sobre el sitio y una base de conocimiento propia usando RAG.

## Dominio elegido
Institución simulada: **Ministerio de Trabajo y Atención Laboral de Guatemala**.

El agente responde sobre:
- horarios de atención;
- trámites laborales;
- preguntas frecuentes;
- extractos normativos resumidos;
- requisitos de servicios;
- dudas de seguimiento dentro de la misma sesión.

## Tecnologías

- Backend: Python + FastAPI
- Agente: LangChain + LangGraph
- RAG: chunking + embeddings + FAISS + retriever
- Frontend: HTML, CSS y JavaScript
- Memoria: historial en memoria por `session_id`
- Tool adicional: consulta de horarios por área

## Estructura

```txt
agente_soporte_web_rag/
├── backend/
│   ├── app/
│   │   ├── agent.py
│   │   ├── config.py
│   │   ├── ingest.py
│   │   ├── main.py
│   │   ├── memory.py
│   │   ├── models.py
│   │   ├── rag.py
│   │   └── tools.py
│   └── requirements.txt
├── data/
│   ├── faq.md
│   ├── normativa.md
│   ├── pagina_sitio.md
│   └── tramites.md
├── frontend/
│   └── static/
│       ├── index.html
│       ├── script.js
│       └── style.css
├── .env.example
└── README.md
```

## Instalación en Windows PowerShell

### 1. Crear entorno virtual

```powershell
cd agente_soporte_web_rag
python -m venv venv
.\venv\Scripts\activate
```

### 2. Instalar dependencias

```powershell
pip install -r backend/requirements.txt
```

### 3. Configurar variables de entorno

Copia `.env.example` a `.env`:

```powershell
copy .env.example .env
```

Puedes usar OpenAI o Groq.

Para OpenAI:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=tu_api_key
OPENAI_MODEL=gpt-4o-mini
```

Para Groq:

```env
LLM_PROVIDER=groq
GROQ_API_KEY=tu_api_key
GROQ_MODEL=llama-3.1-8b-instant
```

### 4. Crear la base vectorial

```powershell
cd backend
python -m app.ingest
```

### 5. Levantar el backend

```powershell
uvicorn app.main:app --reload
```

### 6. Abrir el sitio

En el navegador:

```txt
http://127.0.0.1:8000/static/index.html
```

## Casos de prueba

### Caso 1: Pregunta sobre contenido del sitio

Pregunta:

```txt
¿Qué servicios ofrece la institución?
```

### Caso 2: Pregunta sobre documentos o normativa

Pregunta:

```txt
¿Qué indica la normativa sobre el pago del salario?
```

### Caso 3: Pregunta de seguimiento

Primera pregunta:

```txt
¿Qué necesito para registrar un contrato laboral?
```

Seguimiento:

```txt
¿Y cuánto tiempo tarda ese trámite?
```

### Caso 4: Fuera de dominio

Pregunta:

```txt
¿Cuál es la mejor tarjeta gráfica para videojuegos?
```

Respuesta esperada: el agente debe indicar que no tiene información suficiente porque está fuera del dominio laboral.

## Evidencia técnica para el informe

El proyecto cumple con:

| Requisito | Implementación |
|---|---|
| Página simulada | `frontend/static/index.html` |
| Chat embebido | `frontend/static/script.js` y `style.css` |
| Base de conocimiento | carpeta `data/` |
| Chunking | `RecursiveCharacterTextSplitter` en `ingest.py` |
| Embeddings | `HuggingFaceEmbeddings` |
| Vector store | FAISS |
| Retrieval | `retriever.invoke()` en `rag.py` |
| LLM | OpenAI o Groq según `.env` |
| LangGraph | grafo en `agent.py` |
| Memoria conversacional | `memory.py` |
| Tool adicional | `consultar_horario_area` en `tools.py` |
| Manejo fuera de dominio | prompt y validación por contexto recuperado |

## Nota

Este proyecto es una simulación académica. No representa información oficial ni asesoría legal real.
