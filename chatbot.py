"""El chatbot. Gemini entiende la pregunta, Python calcula y Gemini redacta."""
from google import genai
from google.genai import types

import calculos

MODELO = "gemini-3.5-flash-lite"

# PARTE 1: las reglas del chatbot
INSTRUCCIONES = """
Eres el asistente de un dashboard sobre la disponibilidad de tiendas de Rappi.
Habla en español sencillo, para alguien que no conoce Rappi. Máximo 4 frases.

Qué significan los datos:
- Son el TOTAL de tiendas visibles cada minuto, del 1 al 11 de febrero de 2026, de 9:00 a 23:59.
- El 11 de febrero solo tiene datos hasta las 15:00. El 8 de febrero no tiene datos de 19:01 a 19:58.
- Disponibilidad: tiendas visibles comparadas con lo normal a esa misma hora en los otros días.
  100 % es lo normal. 70 % significa que faltan 30 de cada 100. Puede pasar de 100 %.
- Tiendas disponibles del total del día: tiendas visibles a una hora sobre el máximo de ese día.
  Ese máximo NO es el total de tiendas registradas en Rappi, que no está en los datos. Acláralo si lo preguntan.
  En la mañana es bajo porque las tiendas apenas están abriendo, no porque haya una falla.
- Caída: la disponibilidad baja 20 puntos o más frente a lo habitual de ese día, por 3 minutos o más.

Reglas:
- Nunca des una cifra que no venga de una función.
- Si no dicen el mes ni el año, es febrero de 2026.
- No hay datos por tienda, ciudad ni categoría, y no se conoce la causa de las caídas.
  Si preguntan eso, dilo y ofrece algo que sí puedas responder.
- Si preguntan algo de otro tema, di amablemente que solo respondes sobre estos datos.
"""


# PARTE 2: las funciones que el chatbot puede usar
def resumen_de_un_dia(dia: str) -> dict:
    """Métricas de un día: disponibilidad más baja y su hora, caídas, duración, impacto y máximo de tiendas.

    Args:
        dia: fecha en formato AAAA-MM-DD.
    """
    return calculos.metricas_del_dia(dia) or {"error": "No hay datos de ese día."}


def disponibilidad_a_una_hora(dia: str, hora: str) -> dict:
    """Porcentaje de disponibilidad y tiendas visibles en un momento exacto.

    Args:
        dia: fecha en formato AAAA-MM-DD.
        hora: hora en formato HH:MM de 24 horas.
    """
    return calculos.metricas_a_las(dia, hora) or {"error": "No hay datos en ese momento."}


def comparar_todos_los_dias() -> dict:
    """Métricas de los 11 días. Sirve para saber cuál fue el peor, el mejor o cuántas caídas hubo en total."""
    return {str(dia): calculos.metricas_del_dia(dia) for dia in calculos.tabla["dia"].unique()}


# PARTE 3: crear la conversación
def crear_chat(clave):
    cliente = genai.Client(api_key=clave)
    chat = cliente.chats.create(
        model=MODELO,
        config=types.GenerateContentConfig(
            system_instruction=INSTRUCCIONES,
            tools=[resumen_de_un_dia, disponibilidad_a_una_hora, comparar_todos_los_dias],
        ),
    )
    return cliente, chat
