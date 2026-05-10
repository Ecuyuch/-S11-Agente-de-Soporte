from langchain_core.tools import tool

HORARIOS = {
    "inspeccion": "Inspección Laboral atiende de lunes a viernes de 8:00 a 16:00 horas.",
    "contratos": "Registro de Contratos atiende de lunes a viernes de 8:00 a 15:30 horas.",
    "conciliacion": "Conciliación Laboral atiende de lunes a viernes de 9:00 a 15:00 horas.",
    "general": "La institución atiende de lunes a viernes de 8:00 a 16:00 horas."
}

@tool
def consultar_horario_area(area: str) -> str:
    """Consulta el horario de atención de un área institucional."""
    area_normalizada = area.lower().strip()
    for clave, valor in HORARIOS.items():
        if clave in area_normalizada:
            return valor
    return HORARIOS["general"]

def detect_tool_need(question: str):
    q = question.lower()
    if "horario" in q or "hora" in q or "atienden" in q or "atención" in q:
        if "inspe" in q:
            return "inspeccion"
        if "contrato" in q:
            return "contratos"
        if "concili" in q:
            return "conciliacion"
        return "general"
    return None
