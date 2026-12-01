from fastapi import APIRouter, HTTPException
from models import Jugador
from crud import jugadores as crud

router = APIRouter(prefix="/jugadores", tags=["Jugadores"])

@router.post("", status_code=201)
def crear(datos: Jugador):
    return crud.crear(datos.model_dump())

@router.get("")
def leer_todos(activo: bool | None = None, filtro: str | None = None, valor: str | None = None):
    permitidos = ('nombre', 'posicion')
    if filtro and filtro not in permitidos:
        raise HTTPException(status_code=400, detail="Filtro permitido: " + ", ".join(permitidos))
    return crud.leer_todos(activo, filtro, valor)

@router.get("/{item_id}")
def leer_uno(item_id: int):
    return crud.leer_uno(item_id)

@router.put("/{item_id}")
def actualizar(item_id: int, cambios: dict):
    return crud.actualizar(item_id, cambios)

@router.delete("/{item_id}")
def eliminar(item_id: int):
    return crud.eliminar(item_id)
