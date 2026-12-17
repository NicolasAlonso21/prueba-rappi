"""Dibuja la conversación con burbujas, como un chat de celular."""
import html
import re

TITULO = '<div class="titulo-chat">Chatbot - Disponibilidad de tiendas</div>'

ESTILOS = """
<style>
.titulo-chat { background: #FF441F; color: #FFFFFF; font-size: 18px; font-weight: 700; line-height: 1.3;
               border-radius: 16px; padding: 14px 18px; }
.chat { height: calc(100vh - 235px); min-height: 220px; overflow-y: auto;
        display: flex; flex-direction: column-reverse; gap: 14px; padding-right: 4px; }
.burbuja { max-width: 88%; padding: 14px 16px 10px; font-size: 15px; line-height: 1.45;
           overflow-wrap: anywhere; }
.mia { align-self: flex-end; background: #FF441F; color: #FFFFFF; font-weight: 500;
       border-radius: 22px 0 22px 22px; }
.bot { align-self: flex-start; background: #FFFFFF; color: #111111;
       border-radius: 0 22px 22px 22px; }
.nombre { color: #D93210; font-weight: 600; font-size: 14px; }
.hora { font-size: 12px; margin-top: 6px; }
.mia .hora { text-align: right; }
.bot .hora { color: #6B7280; }
/* Chat fijo: la barra lateral no se desplaza, solo la lista de mensajes */
[data-testid="stSidebarContent"] { overflow: hidden !important; }
[data-testid="stSidebarUserContent"] { padding-bottom: 0 !important; }
.chat { scrollbar-width: thin; scrollbar-color: #C3C9D4 transparent; }
[data-testid="stSidebar"] [data-testid="stChatInput"] > div { border-radius: 26px; }
</style>
"""


def burbuja(rol, texto, hora):
    # escape evita que un texto con código HTML dañe la página
    texto = html.escape(texto.strip())
    texto = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", texto).replace("\n", "<br>")
    if rol == "user":
        return f'<div class="burbuja mia">{texto}<div class="hora">{hora}</div></div>'
    return (f'<div class="burbuja bot"><div class="nombre">Asistente</div>{texto}'
            f'<div class="hora">{hora}</div></div>')


def dibujar(mensajes):
    # Van al revés porque el estilo column-reverse mantiene visible el último mensaje
    burbujas = [burbuja(*mensaje) for mensaje in reversed(mensajes)]
    return ESTILOS + '<div class="chat">' + "".join(burbujas) + "</div>"
