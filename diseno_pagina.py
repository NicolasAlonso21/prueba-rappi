"""Colores, tarjetas y secciones de la página."""
import base64
from pathlib import Path

# Cada estado tiene siempre el mismo color: (fondo, texto, etiqueta)
ESTADOS = {
    "normal": ("#DDF5E6", "#0B6B35", "Normal"),
    "atencion": ("#FFEBC2", "#8A4B00", "Atención"),
    "critico": ("#FFD9D6", "#A81616", "Crítico"),
}

ESTILOS = """
<style>
.encabezado { background: linear-gradient(100deg, #FF441F, #E02D0A); border-radius: 22px; padding: 20px 26px;
              display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }
.encabezado .logo { background: #FFFFFF; border-radius: 16px; padding: 10px 18px; display: flex; }
.encabezado img { width: 104px; }
.encabezado .titulo { color: #FFFFFF; font-size: 32px; font-weight: 700; line-height: 1.15; }
.encabezado .sub { color: #FFFFFF; font-size: 16px; font-weight: 600; margin-top: 4px; }

.conclusion { border-radius: 18px; padding: 16px 22px; font-size: 18px; font-weight: 600; }

.tarjetas { display: grid; gap: 16px; grid-template-columns: repeat(3, 1fr); }
@media (max-width: 1100px) { .tarjetas { grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); } }
.tarjeta { border-radius: 20px; padding: 18px 20px; }
.tarjeta .arriba { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
.tarjeta .nombre-m { font-size: 15px; font-weight: 600; color: #2B2B2B; line-height: 1.3; }
.tarjeta .etiqueta { color: #FFFFFF; font-size: 12px; font-weight: 600; border-radius: 20px;
                     padding: 3px 10px; white-space: nowrap; }
.tarjeta .valor { font-size: 38px; font-weight: 700; line-height: 1.2; margin: 8px 0 4px; }
.tarjeta .nota { font-size: 14px; color: #4A4A4A; line-height: 1.35; }

.total { background: #1E2A4A; border-radius: 20px; padding: 20px 24px; color: #FFFFFF; }
.total .nombre-t { font-size: 16px; font-weight: 600; }
.total .cifra { font-size: 38px; font-weight: 700; line-height: 1.2; margin: 6px 0 12px; }
.total .cifra span { font-size: 22px; font-weight: 600; color: #C9D2EA; }
.total .barra { background: #44527A; border-radius: 20px; height: 14px; overflow: hidden; }
.total .lleno { background: #FF6A4A; height: 100%; border-radius: 20px; }
.total .nota-t { font-size: 14px; color: #DCE3F5; margin-top: 10px; line-height: 1.4; }

.tabla { width: 100%; border-collapse: collapse; font-size: 15px; }
.tabla th { background: #1E2A4A; color: #FFFFFF; text-align: left; padding: 10px 14px; }
.tabla td { padding: 10px 14px; border-bottom: 1px solid #E6E9F0; color: #2B2B2B; }

.st-key-filtros, .st-key-grafica, .st-key-detalle {
    background: #FFFFFF; border-radius: 20px; padding: 20px 24px; border: 1px solid #E1E5EE; }
.st-key-grafica h3, .st-key-detalle h3 { color: #1E2A4A; }
[data-testid="stMainBlockContainer"] { padding-top: 4rem; }
</style>
"""


def estado_de(porcentaje):
    """90 % o más es normal, de 70 a 89 % es atención y menos de 70 % es crítico."""
    if porcentaje >= 90:
        return "normal"
    return "atencion" if porcentaje >= 70 else "critico"


def encabezado(titulo, subtitulo):
    logo = base64.b64encode(Path("Rappi_logo.svg").read_bytes()).decode()
    return (f'{ESTILOS}<div class="encabezado"><div class="logo">'
            f'<img alt="Rappi" src="data:image/svg+xml;base64,{logo}"></div>'
            f'<div><div class="titulo">{titulo}</div><div class="sub">{subtitulo}</div></div></div>')


def conclusion(texto, estado):
    color = ESTADOS[estado][1]
    return f'<div class="conclusion" style="background:{color};color:#FFFFFF">{texto}</div>'


def tarjeta(nombre, valor, nota, estado):
    fondo, color, etiqueta = ESTADOS[estado] if estado else ("#E4E8F2", "#1E2A4A", "")
    marca = f'<span class="etiqueta" style="background:{color}">{etiqueta}</span>' if etiqueta else ""
    return (f'<div class="tarjeta" style="background:{fondo}">'
            f'<div class="arriba"><span class="nombre-m">{nombre}</span>{marca}</div>'
            f'<div class="valor" style="color:{color}">{valor}</div><div class="nota">{nota}</div></div>')


def tarjetas(lista):
    return '<div class="tarjetas">' + "".join(tarjeta(*datos) for datos in lista) + "</div>"


def tiendas_del_dia(hora, disponibles, total, porcentaje, hora_total):
    return (f'<div class="total"><div class="nombre-t">Tiendas disponibles a las {hora}</div>'
            f'<div class="cifra">{disponibles} <span>/ {total} ({porcentaje} %)</span></div>'
            f'<div class="barra"><div class="lleno" style="width:{porcentaje}%"></div></div>'
            f'<div class="nota-t">El total es el máximo de tiendas visibles ese día, a las {hora_total}. '
            f'En la mañana es normal que sea bajo, porque las tiendas apenas están abriendo.</div></div>')


def tabla(filas):
    titulos = "".join(f"<th>{t}</th>" for t in filas[0])
    cuerpo = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in fila.values()) + "</tr>" for fila in filas)
    return f'<table class="tabla"><tr>{titulos}</tr>{cuerpo}</table>'
