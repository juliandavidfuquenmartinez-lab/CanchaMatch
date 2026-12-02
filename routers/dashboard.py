from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from database import get_db
from plantillas import plantillas
from servicios import estadisticas
from servicios.negociacion import quiere_json
from tablas import Equipo, Jugador, Partido

router = APIRouter()


@router.get("/dashboard")
def dashboard(request: Request, db: Session = Depends(get_db)):
    tabla = estadisticas.tabla_posiciones(db)
    posiciones = estadisticas.jugadores_por_posicion(db)

    resumen = {
        "equipos": db.query(Equipo).filter(Equipo.activo == True).count(),
        "jugadores": db.query(Jugador).filter(Jugador.activo == True).count(),
        "partidos": db.query(Partido).filter(Partido.activo == True, Partido.goles_local.isnot(None)).count(),
        "goles": sum(fila["gf"] for fila in tabla),
    }

    # Si el cliente pide JSON, se responde antes de armar la página
    if quiere_json(request):
        return {
            "resumen": resumen,
            "tabla_posiciones": tabla,
            "jugadores_por_posicion": posiciones,
        }

    return plantillas.TemplateResponse(
        request,
        "dashboard.html",
        {
            "resumen": resumen,
            "tabla": tabla,
            "equipos_nombres": [f["equipo"] for f in tabla],
            "equipos_goles": [f["gf"] for f in tabla],
            "posiciones_nombres": [p["posicion"] for p in posiciones],
            "posiciones_totales": [p["total"] for p in posiciones],
        },
    )
