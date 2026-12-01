from typing import Optional
from pydantic import BaseModel, Field

class Equipo(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    categoria: str = "Amateur"
    ciudad: str = "Bogota"

class Jugador(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    posicion: str = "Por definir"
    edad: int = Field(ge=5, le=100)
    equipo_id: Optional[int] = None

class Partido(BaseModel):
    equipo_local_id: int
    equipo_visitante_id: int
    fecha: str
    ubicacion: str = Field(min_length=2, max_length=120)
    goles_local: Optional[int] = Field(default=None, ge=0)
    goles_visitante: Optional[int] = Field(default=None, ge=0)
