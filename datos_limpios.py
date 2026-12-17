from pathlib import Path
import pandas as pd


# PARTE 1: la receta para limpiar UN archivo
def leer_csv(ruta):
    tabla = pd.read_csv(ruta)
    girada = tabla.iloc[:, 4:].T
    texto = girada.index.str[4:24]
    girada.index = pd.to_datetime(texto, format="%b %d %Y %H:%M:%S")
    girada.columns = ["tiendas"]
    return girada


# PARTE 2: buscar los 201 archivos
archivos = list(Path("csv").glob("*.csv"))
print("Archivos:", len(archivos))

# PARTE 3: aplicar la receta a cada archivo
partes = []
for archivo in archivos:
    partes.append(leer_csv(archivo))

# PARTE 4: pegar todas las tablas en una sola
todo = pd.concat(partes)
print("Lecturas:", len(todo))

# PARTE 5: quitar fechas repetidas y ordenar
todo = todo[~todo.index.duplicated()]
todo = todo.sort_index()
print("Únicas:", len(todo))

# PARTE 6: guardar el resultado
todo.to_csv("datos_limpios.csv", index_label="fecha")
print("Guardado")