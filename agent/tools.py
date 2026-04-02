# agent/tools.py — Herramientas del agente
# Generado por AgentKit para Fisioprotema

"""
Herramientas específicas de Fisioprotema.
Incluye funciones para responder preguntas frecuentes y gestionar solicitudes de citas.
"""

import os
import yaml
import logging
from datetime import datetime

logger = logging.getLogger("agentkit")


def cargar_info_negocio() -> dict:
    """Carga la información del negocio desde business.yaml."""
    try:
        with open("config/business.yaml", "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.error("config/business.yaml no encontrado")
        return {}


def obtener_horario() -> dict:
    """Retorna el horario de atención de Fisioprotema."""
    info = cargar_info_negocio()
    horario = info.get("negocio", {}).get("horario", "No disponible")
    return {
        "horario": horario,
        "esta_abierto": _calcular_si_abierto(),
    }


def _calcular_si_abierto() -> bool:
    """Calcula si la clínica está abierta en este momento."""
    ahora = datetime.now()
    dia_semana = ahora.weekday()  # 0=Lunes, 6=Domingo
    hora = ahora.hour
    minuto = ahora.minute
    hora_decimal = hora + minuto / 60

    # Solo abre Lunes a Viernes (0-4)
    if dia_semana > 4:
        return False

    # Franja mañana: 10:00 - 13:00
    if 10.0 <= hora_decimal < 13.0:
        return True

    # Franja tarde: 16:00 - 20:30
    if 16.0 <= hora_decimal < 20.5:
        return True

    return False


def buscar_en_knowledge(consulta: str) -> str:
    """
    Busca información relevante en los archivos de /knowledge.
    Retorna el contenido más relevante encontrado.
    """
    resultados = []
    knowledge_dir = "knowledge"

    if not os.path.exists(knowledge_dir):
        return "No hay archivos de conocimiento disponibles."

    for archivo in os.listdir(knowledge_dir):
        ruta = os.path.join(knowledge_dir, archivo)
        if archivo.startswith(".") or not os.path.isfile(ruta):
            continue
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
                if consulta.lower() in contenido.lower():
                    resultados.append(f"[{archivo}]: {contenido[:500]}")
        except (UnicodeDecodeError, IOError):
            continue

    if resultados:
        return "\n---\n".join(resultados)
    return "No encontré información específica sobre eso en mis archivos."


# ── Gestión de solicitudes de cita ─────────────────────────────

def registrar_solicitud_cita(
    telefono: str,
    nombre: str,
    servicio: str,
    es_paciente_nuevo: bool,
    disponibilidad: str
) -> dict:
    """
    Registra una solicitud de cita del paciente.
    En una implementación completa, esto se conectaría a un sistema de agenda.

    Args:
        telefono: Número de teléfono del paciente
        nombre: Nombre completo del paciente
        servicio: Servicio solicitado (fisioterapia, rehabilitación, psicología)
        es_paciente_nuevo: True si es primera visita
        disponibilidad: Descripción de disponibilidad horaria del paciente

    Returns:
        Diccionario con los datos registrados y confirmación
    """
    logger.info(
        f"Solicitud de cita — Paciente: {nombre} | Servicio: {servicio} | "
        f"Nuevo: {es_paciente_nuevo} | Disponibilidad: {disponibilidad} | Tel: {telefono}"
    )

    return {
        "confirmado": True,
        "nombre": nombre,
        "servicio": servicio,
        "es_paciente_nuevo": es_paciente_nuevo,
        "disponibilidad": disponibilidad,
        "telefono": telefono,
        "mensaje": (
            f"Solicitud registrada correctamente para {nombre}. "
            "El equipo de Fisioprotema se pondrá en contacto para confirmar el horario exacto."
        )
    }


def obtener_servicios() -> list[dict]:
    """Retorna la lista de servicios disponibles en la clínica."""
    return [
        {
            "nombre": "Fisioterapia deportiva",
            "descripcion": (
                "Tratamiento y prevención de lesiones musculoesqueléticas relacionadas "
                "con la práctica deportiva. Incluye electroestimulación, masoterapia, "
                "vendaje neuromuscular y movilización articular."
            )
        },
        {
            "nombre": "Rehabilitación física",
            "descripcion": (
                "Recuperación funcional tras cirugías, accidentes, lesiones crónicas "
                "o enfermedades. Programas personalizados para cada paciente."
            )
        },
        {
            "nombre": "Psicología clínica y deportiva",
            "descripcion": (
                "Atención psicológica para el bienestar mental, gestión del estrés, "
                "ansiedad, rendimiento deportivo y acompañamiento en procesos de recuperación."
            )
        },
    ]
