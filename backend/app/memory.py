from typing import Dict, List
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage

SESSION_MEMORY: Dict[str, List[BaseMessage]] = {}

MAX_MESSAGES = 8

def get_history(session_id: str) -> List[BaseMessage]:
    return SESSION_MEMORY.get(session_id, [])[-MAX_MESSAGES:]

def save_turn(session_id: str, user_message: str, assistant_message: str) -> None:
    history = SESSION_MEMORY.setdefault(session_id, [])
    history.append(HumanMessage(content=user_message))
    history.append(AIMessage(content=assistant_message))
    SESSION_MEMORY[session_id] = history[-MAX_MESSAGES:]
