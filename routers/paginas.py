from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from tablas import Equipo

router = APIRouter()
plantillas = Jinja2Templates(directory="templates")


@router.get("/equipos")
def listar_equipos(request: Request, q: str = "", db: Session = Depends(get_db)):
    consulta = db.query(Equipo).filter(Equipo.activo == True)
    if q:
        consulta = consulta.filter(Equipo.nombre.ilike(f"%{q}%"))
    return plantillas.TemplateResponse(
        request, "equipos.html", {"equipos": consulta.all(), "q": q}
    )