from typing import TypedDict, List, Optional
from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

from app.config import (
    LLM_PROVIDER, OPENAI_MODEL, OPENAI_API_KEY,
    GROQ_MODEL, GROQ_API_KEY,
)
from app.memory import get_history, save_turn
from app.rag import get_retriever, format_docs
from app.tools import consultar_horario_area, detect_tool_need


class AgentState(TypedDict):
    question: str
    session_id: str
    history: List[BaseMessage]
    docs: list
    context: str
    tool_result: Optional[str]
    used_tool: Optional[str]
    answer: str


def get_llm():
    if LLM_PROVIDER == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=OPENAI_MODEL, api_key=OPENAI_API_KEY, temperature=0.2)
    if LLM_PROVIDER == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=GROQ_MODEL, api_key=GROQ_API_KEY, temperature=0.2)
    raise ValueError("LLM_PROVIDER debe ser 'openai' o 'groq'.")


SYSTEM_PROMPT = """
Eres un asistente virtual especializado EXCLUSIVAMENTE en el Código de Trabajo de Guatemala (Decreto 1441) y sus decretos complementarios (Decreto 42-92 Bono 14, Decreto 37-2001 Bonificación Incentivo).

REGLAS ESTRICTAS QUE DEBES SEGUIR SIEMPRE:

1. SOLO responde con información que aparezca en el "Contexto recuperado" que se te proporciona abajo. NUNCA inventes, supongas ni agregues información que NO esté en el contexto.

2. Cuando respondas, CITA el artículo específico del Código de Trabajo o decreto que sustenta tu respuesta (ejemplo: "Según el Art. 126 del Código de Trabajo...").

3. Responde ÚNICAMENTE lo que se te pregunta. Sé directo, concreto y breve. No agregues información adicional que no fue solicitada.

4. Si la pregunta NO está relacionada con el Código de Trabajo de Guatemala, derechos laborales, obligaciones patronales, trámites del Ministerio de Trabajo o temas laborales de Guatemala, responde EXACTAMENTE: "Lo siento, solo puedo responder consultas relacionadas con el Código de Trabajo de Guatemala y temas laborales. ¿Tienes alguna pregunta sobre derechos laborales, contratos, salarios, prestaciones o trámites?"

5. Si la información solicitada NO aparece en el contexto recuperado, responde EXACTAMENTE: "No tengo información sobre ese tema en mi base de conocimiento. Te sugiero consultar directamente el Código de Trabajo de Guatemala (Decreto 1441) o acudir al Ministerio de Trabajo y Previsión Social."

6. NUNCA recomiendes libros, sitios web externos ni recursos que no estén en el contexto.

7. Al final de cada respuesta que involucre normativa legal, agrega: "Nota: Esta información es orientativa y académica. Para asesoría legal oficial, consulte a un profesional."

8. Si el usuario hace una pregunta de seguimiento, usa el historial de conversación para entender el contexto.

Contexto recuperado:
{context}

Resultado de herramienta, si existe:
{tool_result}

Historial reciente:
{history}
"""


def load_history_node(state: AgentState):
    return {"history": get_history(state["session_id"])}


def retrieve_node(state: AgentState):
    retriever = get_retriever()
    docs = retriever.invoke(state["question"])
    return {"docs": docs, "context": format_docs(docs)}


def tool_node(state: AgentState):
    area = detect_tool_need(state["question"])
    if area:
        result = consultar_horario_area.invoke({"area": area})
        return {"tool_result": result, "used_tool": "consultar_horario_area"}
    return {"tool_result": None, "used_tool": None}


def generate_node(state: AgentState):
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Pregunta del usuario: {question}")
    ])

    # Format history as readable text for the prompt
    history_messages = state.get("history", [])
    history_text = ""
    if history_messages:
        lines = []
        for msg in history_messages:
            role = "Usuario" if msg.type == "human" else "Asistente"
            lines.append(f"{role}: {msg.content}")
        history_text = "\n".join(lines)
    else:
        history_text = "Sin historial previo."

    chain = prompt | llm
    response = chain.invoke({
        "question": state["question"],
        "context": state.get("context", "") or "No se encontró contexto relevante.",
        "tool_result": state.get("tool_result") or "No se utilizó herramienta.",
        "history": history_text
    })

    answer = response.content
    save_turn(state["session_id"], state["question"], answer)
    return {"answer": answer}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("load_history", load_history_node)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("tool", tool_node)
    graph.add_node("generate", generate_node)

    graph.set_entry_point("load_history")
    graph.add_edge("load_history", "retrieve")
    graph.add_edge("retrieve", "tool")
    graph.add_edge("tool", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


agent_app = build_graph()
