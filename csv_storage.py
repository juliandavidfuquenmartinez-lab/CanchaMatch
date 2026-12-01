import csv
import os
from fastapi import HTTPException

CARPETA = os.path.join(os.path.dirname(__file__), "data")
COLUMNAS = {
    "equipos": ["id", "nombre", "categoria", "ciudad", "activo"],
    "jugadores": ["id", "nombre", "posicion", "edad", "equipo_id", "activo"],
    "partidos": ["id", "equipo_local_id", "equipo_visitante_id", "fecha", "ubicacion", "goles_local", "goles_visitante", "activo"],
}

def preparar():
    os.makedirs(CARPETA, exist_ok=True)
    for nombre, columnas in COLUMNAS.items():
        archivo = os.path.join(CARPETA, nombre + ".csv")
        if not os.path.exists(archivo):
            with open(archivo, "w", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=columnas).writeheader()

def leer(nombre):
    preparar()
    with open(os.path.join(CARPETA, nombre + ".csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def guardar(nombre, registros):
    preparar()
    with open(os.path.join(CARPETA, nombre + ".csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS[nombre])
        escritor.writeheader()
        escritor.writerows(registros)

def convertir(registro):
    resultado = dict(registro)
    for campo in ("id", "edad", "equipo_id", "equipo_local_id", "equipo_visitante_id", "goles_local", "goles_visitante"):
        if campo in resultado:
            resultado[campo] = int(resultado[campo]) if resultado[campo] else None
    if "activo" in resultado:
        resultado["activo"] = resultado["activo"].lower() == "true"
    return resultado

def nuevo_id(registros):
    return max((int(r["id"]) for r in registros), default=0) + 1

def buscar(nombre, item_id):
    for r in leer(nombre):
        if int(r["id"]) == item_id:
            return r
    raise HTTPException(status_code=404, detail=f"No existe el registro con ID {item_id}.")
