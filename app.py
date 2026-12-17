import os
from datetime import datetime, time, timedelta, timezone

import plotly.express as px
import streamlit as st
from google.genai import errors

import calculos
import chatbot
import diseno_chat
import diseno_pagina as diseno

st.set_page_config(page_title="Disponibilidad de tiendas", layout="wide",
                   initial_sidebar_state=380)  # 380 = ancho del chat


MAX_PREGUNTAS = 30  # por visita, para cuidar el límite gratis de Gemini


def leer_clave():
    """En Railway la clave es una variable de entorno. En tu computador está en secrets.toml."""
    clave = os.environ.get("GEMINI_API_KEY")
    if clave:
        return clave
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


def millones(numero):
    return f"{numero / 1_000_000:.1f} millones".replace(".", ",")


def con_puntos(numero):
    return f"{numero:,}".replace(",", ".")


# PARTE 1: encabezado y filtros
st.html(diseno.encabezado("Disponibilidad de tiendas", "Del 1 al 11 de febrero de 2026, hora de Colombia"))

tabla = calculos.tabla
dias = sorted(tabla["dia"].unique())
with st.container(key="filtros"):
    col1, col2 = st.columns(2, gap="large")
    dia = col1.selectbox("Día", dias, index=9, format_func=lambda d: d.strftime("%d/%m/%Y"))
    hora = col2.slider("Hora", time(9, 0), time(23, 59), time(16, 0), step=timedelta(minutes=5))
    st.write("**100 %** significa que hay tantas tiendas visibles como es normal a esa hora. "
             "**70 %** significa que faltan 30 de cada 100.")

m = calculos.metricas_del_dia(dia)
momento = calculos.metricas_a_las(dia, hora)

# PARTE 2: conclusión en una frase
minima, caidas, minutos = m["disponibilidad_mas_baja"], m["numero_de_caidas"], m["minutos_en_caida"]
tiempo_bien = m["tiempo_con_buena_disponibilidad"]
peor_texto = f"El peor momento fue a las {m['hora_mas_baja']}, con {minima} % de disponibilidad."
if caidas > 0:
    frase = f"Caídas en este día: {caidas}. Duraron {minutos} minutos en total. {peor_texto}"
    estado_dia = "critico" if minima < 70 else "atencion"
elif tiempo_bien < 50:
    frase = f"No hubo caídas bruscas, pero la disponibilidad estuvo baja casi todo el día. {peor_texto}"
    estado_dia = "atencion"
else:
    frase = "Día normal: no hubo caídas bruscas."
    estado_dia = "normal"
st.html(diseno.conclusion(frase, estado_dia))

# Tiendas disponibles / total del día
if momento:
    st.html(diseno.tiendas_del_dia(
        f"{hora:%H:%M}", con_puntos(momento["tiendas_visibles"]), con_puntos(momento["maximo_de_tiendas_del_dia"]),
        momento["porcentaje_del_maximo_del_dia"], m["hora_del_maximo"]))

# PARTE 3: métricas. Cada tarjeta lleva: nombre, valor, explicación y estado (color)
estado_caidas = "normal" if caidas == 0 else ("atencion" if minutos < 15 else "critico")
st.html(diseno.tarjetas([
    (f"Disponibilidad a las {hora:%H:%M}",
     f"{momento['disponibilidad']} %" if momento else "Sin datos",
     "Comparada con lo normal a esa hora",
     diseno.estado_de(momento["disponibilidad"]) if momento else None),
    ("Disponibilidad más baja", f"{minima} %", f"A las {m['hora_mas_baja']}", diseno.estado_de(minima)),
    ("Caídas en el día", caidas, "Bajones de 20 puntos o más, por 3 minutos o más", estado_caidas),
    ("Duración de las caídas", f"{minutos} min", "Suma de todas las caídas del día", estado_caidas),
    ("Tiendas que faltaban en el peor momento", millones(m["tiendas_que_faltaban"]),
     f"Frente a lo normal a las {m['hora_mas_baja']}", diseno.estado_de(minima)),
    ("Tiempo con buena disponibilidad", f"{tiempo_bien} %", "Parte del día con 90 % o más",
     diseno.estado_de(tiempo_bien)),
]))

# PARTE 4: gráfica del día, con una franja de color por estado
del_dia = tabla[tabla["dia"] == dia]
with st.container(key="grafica"):
    st.subheader("Disponibilidad durante el día")
    tope = max(125, del_dia["disponibilidad"].max() + 5)
    grafica = px.line(del_dia[["disponibilidad"]].asfreq("1min"), y="disponibilidad",
                      labels={"disponibilidad": "Disponibilidad (%)", "fecha": "Hora"},
                      color_discrete_sequence=["#1E2A4A"])
    for desde, hasta, estado in [(0, 70, "critico"), (70, 90, "atencion"), (90, tope, "normal")]:
        grafica.add_hrect(y0=desde, y1=hasta, fillcolor=diseno.ESTADOS[estado][0],
                          opacity=0.7, line_width=0, layer="below")
    grafica.add_hline(y=100, line_dash="dot", line_color="#5B6478")
    peor = del_dia["disponibilidad"].idxmin()
    grafica.add_scatter(x=[peor], y=[del_dia["disponibilidad"].min()], mode="markers+text",
                        text=[f"<b>{minima} % a las {m['hora_mas_baja']}</b>"], textposition="bottom center",
                        textfont=dict(color="#A81616", size=14), marker=dict(color="#FF441F", size=12),
                        showlegend=False, hoverinfo="skip")
    grafica.update_yaxes(range=[0, tope], showgrid=False)
    grafica.update_xaxes(tickformat="%H:%M", showgrid=False)
    grafica.update_layout(height=400, margin=dict(l=0, r=0, t=10, b=0),
                          paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
    st.plotly_chart(grafica)
    st.caption("Verde: normal (90 % o más). Amarillo: atención (70 a 89 %). Rojo: crítico (menos de 70 %). "
               "Línea punteada: lo normal (100 %).")

# PARTE 5: detalle de las caídas
with st.container(key="detalle"):
    st.subheader("Detalle de las caídas")
    if m["detalle_caidas"]:
        st.html(diseno.tabla(m["detalle_caidas"]))
    else:
        st.write("No hubo caídas este día.")

# PARTE 6: el chatbot, en la barra lateral
SALUDO = ("Hola, pregúntame por la disponibilidad de tiendas del 1 al 11 de febrero. "
          "Por ejemplo: ¿cuál fue el peor día?")


def hora_actual():
    return datetime.now(timezone(timedelta(hours=-5))).strftime("%H:%M")  # hora de Colombia


with st.sidebar:
    st.html(diseno_chat.TITULO)

    # La primera vez creamos la conversación y la guardamos en session_state,
    # porque Streamlit vuelve a ejecutar todo el archivo en cada clic.
    if "chat" not in st.session_state:
        clave = leer_clave()
        if not clave:
            st.info("Falta configurar la clave GEMINI_API_KEY")
            st.stop()
        st.session_state.cliente, st.session_state.chat = chatbot.crear_chat(clave)
        st.session_state.mensajes = [("assistant", SALUDO, hora_actual())]

    mensajes = st.session_state.mensajes
    zona = st.empty()  # espacio que volvemos a dibujar con cada mensaje
    pregunta = st.chat_input("Escribe tu pregunta", max_chars=300)

    if pregunta:
        mensajes.append(("user", pregunta, hora_actual()))
        zona.html(diseno_chat.dibujar(mensajes + [("assistant", "Escribiendo...", hora_actual())]))
        hechas = sum(1 for rol, _, _ in mensajes if rol == "user")
        if hechas > MAX_PREGUNTAS:
            respuesta = "Llegaste al máximo de preguntas de esta visita. Recarga la página para empezar de nuevo."
        else:
            try:
                respuesta = st.session_state.chat.send_message(pregunta).text
                respuesta = respuesta or "No pude responder eso. ¿Lo preguntas de otra forma?"
            except errors.APIError as error:
                print("Error de Gemini:", error.code, error.message)  # sale en la terminal
                if error.code == 429:
                    respuesta = "Se alcanzó el límite gratis. Espera un minuto e intenta de nuevo."
                else:
                    respuesta = "No estoy disponible en este momento. Intenta de nuevo."
        mensajes.append(("assistant", respuesta, hora_actual()))

    zona.html(diseno_chat.dibujar(mensajes))
