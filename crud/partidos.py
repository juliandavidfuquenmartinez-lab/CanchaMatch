from fastapi import HTTPException
from csv_storage import leer, guardar, nuevo_id, buscar, convertir

ARCHIVO = "partidos"

def crear(datos):
    registros = leer(ARCHIVO)
    local = datos["equipo_local_id"]
    visitante = datos["equipo_visitante_id"]
    if local == visitante:
        raise HTTPException(status_code=400, detail="Un equipo no puede jugar contra sí mismo.")
    equipos = {int(e["id"]) for e in leer("equipos") if e["activo"] == "true"}
    if local not in equipos or visitante not in equipos:
        raise HTTPException(status_code=404, detail="Los dos equipos deben existir y estar activos.")
    nuevo = {"id": nuevo_id(registros), **datos, "activo": True}
    fila = {k: "" if v is None else str(v).lower() if isinstance(v, bool) else str(v) for k, v in nuevo.items()}
    registros.append(fila)
    guardar(ARCHIVO, registros)
    return convertir(fila)

def leer_todos(activo=None, filtro=None, valor=None):
    resultado = []
    for r in leer(ARCHIVO):
        if activo is not None and (r["activo"] == "true") != activo:
            continue
        if filtro and valor and valor.lower() not in r.get(filtro, "").lower():
            continue
        resultado.append(convertir(r))
    return resultado

def leer_uno(item_id):
    return convertir(buscar(ARCHIVO, item_id))

def actualizar(item_id, cambios):
    registros = leer(ARCHIVO)
    registro = next((r for r in registros if int(r["id"]) == item_id), None)
    if registro is None:
        raise HTTPException(status_code=404, detail=f"No existe el registro con ID {item_id}.")
    campos = ('equipo_local_id', 'equipo_visitante_id', 'fecha', 'ubicacion', 'goles_local', 'goles_visitante')
    if set(cambios) - set(campos):
        raise HTTPException(status_code=400, detail="Se enviaron campos no permitidos.")
    if "equipo_id" in cambios and cambios["equipo_id"] is not None:
        equipos = leer("equipos")
        if not any(int(e["id"]) == cambios["equipo_id"] and e["activo"] == "true" for e in equipos):
            raise HTTPException(status_code=404, detail="El equipo no existe o está inactivo.")
    if "equipo_local_id" in cambios or "equipo_visitante_id" in cambios:
        local = int(cambios.get("equipo_local_id", registro["equipo_local_id"]))
        visitante = int(cambios.get("equipo_visitante_id", registro["equipo_visitante_id"]))
        if local == visitante:
            raise HTTPException(status_code=400, detail="Un equipo no puede jugar contra sí mismo.")
        equipos = {int(e["id"]) for e in leer("equipos") if e["activo"] == "true"}
        if local not in equipos or visitante not in equipos:
            raise HTTPException(status_code=404, detail="Los dos equipos deben existir y estar activos.")
    for campo, valor in cambios.items():
        if valor is not None:
            registro[campo] = str(valor)
    guardar(ARCHIVO, registros)
    return convertir(registro)

def eliminar(item_id):
    registros = leer(ARCHIVO)
    registro = next((r for r in registros if int(r["id"]) == item_id), None)
    if registro is None:
        raise HTTPException(status_code=404, detail=f"No existe el registro con ID {item_id}.")
    registro["activo"] = "false"
    guardar(ARCHIVO, registros)
    return {"mensaje": "Registro desactivado; se conserva el historial.", "id": item_id}
