from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from servicios import archivos
from tablas import Equipo

router = APIRouter()
plantillas = Jinja2Templates(directory="templates")


def validar_equipo(db: Session, nombre: str, escudo: UploadFile | None) -> str | None:
    """Devuelve un mensaje de error, o None si todo está bien."""
    if len(nombre) < 2:
        return "El nombre debe tener al menos 2 caracteres."
    if db.query(Equipo).filter(Equipo.nombre.ilike(nombre)).first():
        return "Ya existe un equipo con ese nombre."
    if escudo and escudo.filename and not archivos.es_imagen_valida(escudo):
        return "El escudo debe ser una imagen PNG, JPG o WEBP."
    return None


@router.get("/equipos")
def listar_equipos(request: Request, q: str = "", db: Session = Depends(get_db)):
    consulta = db.query(Equipo).filter(Equipo.activo == True)
    if q:
        consulta = consulta.filter(Equipo.nombre.ilike(f"%{q}%"))
    return plantillas.TemplateResponse(
        request, "equipos.html", {"equipos": consulta.all(), "q": q}
    )


@router.get("/equipos/nuevo")
def formulario_equipo(request: Request):
    return plantillas.TemplateResponse(request, "equipo_form.html", {})


@router.post("/equipos/nuevo")
def crear_equipo(
    request: Request,
    nombre: str = Form(...),
    categoria: str = Form("Amateur"),
    ciudad: str = Form("Bogotá"),
    escudo: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    nombre = nombre.strip()

    error = validar_equipo(db, nombre, escudo)
    if error:
        return plantillas.TemplateResponse(
            request,
            "equipo_form.html",
            {"error": error, "nombre": nombre, "ciudad": ciudad},
            status_code=400,
        )

    ruta = None
    if escudo and escudo.filename:
        ruta = archivos.guardar_imagen(escudo)

    db.add(Equipo(nombre=nombre, categoria=categoria, ciudad=ciudad, escudo=ruta))
    db.commit()
    return RedirectResponse("/equipos", status_code=303)