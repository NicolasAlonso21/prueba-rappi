"""Todos los cálculos. Los usan la página (app.py) y el chatbot (chatbot.py)."""
from datetime import time

import pandas as pd


# PARTE 1: leer los datos y calcular el % de disponibilidad
def preparar():
    datos = pd.read_csv("datos_limpios.csv", index_col="fecha", parse_dates=True)
    tabla = datos.resample("1min").median().dropna()
    tabla["dia"] = tabla.index.date
    tabla["hora"] = tabla.index.time
    tabla = tabla[tabla["hora"] >= time(9, 0)]

    # Una fila por hora y una columna por día
    cuadro = tabla.pivot(index="hora", columns="dia", values="tiendas")

    # Lo normal de un día = la mediana de esa misma hora en los OTROS días
    partes = []
    for dia in cuadro.columns:
        normal = cuadro.drop(columns=dia).median(axis=1)
        del_dia = tabla[tabla["dia"] == dia].copy()
        del_dia["normal"] = del_dia["hora"].map(normal)
        partes.append(del_dia)
    tabla = pd.concat(partes)
    tabla["disponibilidad"] = tabla["tiendas"] / tabla["normal"] * 100
    return tabla


# PARTE 2: encontrar las caídas de un día
def buscar_caidas(del_dia):
    habitual = del_dia["disponibilidad"].median()
    bajos = del_dia[del_dia["disponibilidad"] <= habitual - 20]
    # Si pasan más de 5 minutos entre dos momentos bajos, es otra caída
    numero = (bajos.index.to_series().diff() > pd.Timedelta("5min")).cumsum()
    caidas = []
    for _, grupo in bajos.groupby(numero):
        if len(grupo) >= 3:
            caidas.append({
                "Inicio": grupo.index[0].strftime("%H:%M"),
                "Fin": grupo.index[-1].strftime("%H:%M"),
                "Minutos": len(grupo),
                "Disponibilidad más baja": f"{grupo['disponibilidad'].min():.0f} %",
            })
    return pd.DataFrame(caidas, columns=["Inicio", "Fin", "Minutos", "Disponibilidad más baja"])


tabla = preparar()


# PARTE 3: las métricas de un día
def metricas_del_dia(dia):
    del_dia = tabla[tabla["dia"] == pd.Timestamp(dia).date()]
    if del_dia.empty:
        return None
    caidas = buscar_caidas(del_dia)
    peor = del_dia.loc[del_dia["disponibilidad"].idxmin()]
    return {
        "disponibilidad_mas_baja": round(float(peor["disponibilidad"])),
        "hora_mas_baja": peor.name.strftime("%H:%M"),
        "numero_de_caidas": len(caidas),
        "minutos_en_caida": int(caidas["Minutos"].sum()),
        "tiendas_que_faltaban": max(int(peor["normal"] - peor["tiendas"]), 0),
        "tiempo_con_buena_disponibilidad": round(float((del_dia["disponibilidad"] >= 90).mean() * 100)),
        "maximo_de_tiendas": int(del_dia["tiendas"].max()),
        "hora_del_maximo": del_dia["tiendas"].idxmax().strftime("%H:%M"),
        "detalle_caidas": caidas.to_dict("records"),
    }


# PARTE 4: la disponibilidad en un momento exacto
def metricas_a_las(dia, hora):
    momento = pd.Timestamp(f"{dia} {hora}")
    if momento not in tabla.index:
        return None
    fila = tabla.loc[momento]
    # Los datos no traen el total de tiendas registradas.
    # Usamos como total el momento del día con más tiendas visibles.
    total_del_dia = tabla.loc[tabla["dia"] == momento.date(), "tiendas"].max()
    return {
        "disponibilidad": round(float(fila["disponibilidad"])),
        "tiendas_visibles": int(fila["tiendas"]),
        "tiendas_normales_a_esa_hora": int(fila["normal"]),
        "maximo_de_tiendas_del_dia": int(total_del_dia),
        "porcentaje_del_maximo_del_dia": round(float(fila["tiendas"] / total_del_dia * 100)),
    }
