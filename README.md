# Disponibilidad de tiendas Rappi

Aplicación web con un dashboard de la disponibilidad de tiendas (1 al 11 de febrero de 2026) y un chatbot que responde preguntas sobre esos datos.

**Web:** (https://prueba-rappi-production.up.railway.app)

## Cómo funciona

| Archivo | Qué hace |
|---|---|
| `datos_limpios.py` | Une los 201 CSV, quita lecturas repetidas y crea `datos_limpios.csv` |
| `calculos.py` | Calcula las métricas. Lo usan la página y el chatbot |
| `chatbot.py` | Conecta Gemini con las funciones de `calculos.py` |
| `app.py` | La página: filtros, métricas, gráfica y chat |
| `diseno_pagina.py`, `diseno_chat.py` | Colores, tarjetas y burbujas |

Gemini no recibe los CSV. Entiende la pregunta, elige una función, Python calcula y Gemini redacta la respuesta.

Usé AI como guía y apoyo para programar. Yo definí qué debía mostrar la aplicación, ejecuté cada paso y comprobé los resultados.

**Claude, para construir**
- Analizó los 201 CSV conmigo. Así vimos que traen el total de tiendas visibles y no el estado de cada una.
- Me guio paso a paso en la limpieza de los datos con pandas.
- Escribió la mayor parte del código de la página, los cálculos y el chatbot, a partir de lo que le fui pidiendo.
- Me ayudó a entender y corregir errores de instalación, rutas y Git.

**Gemini, dentro del chatbot**
- Entiende la pregunta, elige qué función usar y redacta la respuesta.
- No recibe los CSV ni calcula las métricas: eso lo hace Python. Así es menos probable que invente cifras.

**Lo que pedí y decidí yo**
- Las métricas principales: disponibilidad a una hora, número de caídas, y el punto más bajo con su hora.
- Que la pudiera entender alguien de dentro o de fuera de Rappi.
- La tarjeta de tiendas disponibles sobre el total del día.
- El chat con burbujas, siempre fijo, y los colores de Rappi.

**Cómo lo comprobé**
- Comparé las respuestas del chatbot con las cifras del dashboard.

## Definiciones

- **Disponibilidad:** tiendas visibles frente a la mediana de esa misma hora en los otros días. 100 % es lo normal.
- **Caída:** la disponibilidad baja 20 puntos o más frente a lo habitual del día, por 3 minutos o más.
- **Estados:** normal (90 % o más), atención (70 a 89 %) y crítico (menos de 70 %). Son supuestos propios.

## Limitaciones

- Los CSV traen el total de tiendas visibles, no el estado de cada tienda.
- Las métricas empiezan a las 9:00, porque antes hay muy pocas tiendas y el porcentaje engaña.
- Falta información el 8 de febrero de 19:01 a 19:58, y el 11 solo llega hasta las 15:00.
- Son 11 días, así que lo normal no separa días de semana y fines de semana.
- Los datos no explican la causa de las caídas.

## Cómo ejecutarlo

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

La clave va en `.streamlit/secrets.toml` como `GEMINI_API_KEY = "tu_clave"`. Los CSV originales no están en el repositorio.

## Uso de AI

(Escribe aquí qué hiciste con Claude, qué con Gemini y qué decidiste tú)
