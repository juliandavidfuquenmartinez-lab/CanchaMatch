from datetime import date

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from plantillas import plantillas
from servicios import archivos
from tablas import Equipo, Partido
from servicios.negociacion import equipo_a_dict, quiere_json

router = APIRouter()
CATEGORIAS = ["Amateur", "Juvenil", "Veteranos", "Femenino"]


def obtener_equipo(db: Session, equipo_id: int) -> Equipo:
    equipo = db.get(Equipo, equipo_id)
    if not equipo or not equipo.activo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado.")
    return equipo


def validar_equipo(db: Session, nombre: str, escudo: UploadFile | None, equipo_id: int | None = None) -> str | None:
    """Devuelve un mensaje de error, o None si todo está bien."""
    if len(nombre) < 2:
        return "El nombre debe tener al menos 2 caracteres."

    duplicado = db.query(Equipo).filter(Equipo.nombre.ilike(nombre))
    if equipo_id:  # al editar, el equipo no cuenta como duplicado de sí mismo
        duplicado = duplicado.filter(Equipo.id != equipo_id)
    if duplicado.first():
        return "Ya existe un equipo con ese nombre."

    if escudo and escudo.filename and not archivos.es_imagen_valida(escudo):
        return "El escudo debe ser una imagen PNG, JPG o WEBP."
    return None


@router.get("/equipos")
def listar_equipos(request: Request, q: str = "", error: str = "", db: Session = Depends(get_db)):
    consulta = db.query(Equipo).filter(Equipo.activo == True)
    if q:
        consulta = consulta.filter(Equipo.nombre.ilike(f"%{q}%"))
    equipos = consulta.all()

    if quiere_json(request):
        return [equipo_a_dict(e) for e in equipos]
    return plantillas.TemplateResponse(
        request, "equipos.html", {"equipos": equipos, "q": q, "error": error}
    )


@router.get("/equipos/nuevo")
def formulario_equipo(request: Request):
    return plantillas.TemplateResponse(request, "equipo_form.html", {"categorias": CATEGORIAS})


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
            {"error": error, "nombre": nombre, "ciudad": ciudad, "categoria": categoria, "categorias": CATEGORIAS},
            status_code=400,
        )

    ruta = None
    if escudo and escudo.filename:
        ruta = archivos.guardar_imagen(escudo, db)

    db.add(Equipo(nombre=nombre, categoria=categoria, ciudad=ciudad, escudo=ruta))
    db.commit()
    return RedirectResponse("/equipos", status_code=303)


@router.get("/equipos/{equipo_id}/editar")
def formulario_editar_equipo(request: Request, equipo_id: int, db: Session = Depends(get_db)):
    equipo = obtener_equipo(db, equipo_id)
    return plantillas.TemplateResponse(
        request,
        "equipo_form.html",
        {"equipo": equipo, "nombre": equipo.nombre, "ciudad": equipo.ciudad,
         "categoria": equipo.categoria, "categorias": CATEGORIAS},
    )


@router.post("/equipos/{equipo_id}/editar")
def editar_equipo(
    request: Request,
    equipo_id: int,
    nombre: str = Form(...),
    categoria: str = Form("Amateur"),
    ciudad: str = Form("Bogotá"),
    escudo: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    equipo = obtener_equipo(db, equipo_id)
    nombre = nombre.strip()

    error = validar_equipo(db, nombre, escudo, equipo_id)
    if error:
        return plantillas.TemplateResponse(
            request,
            "equipo_form.html",
            {"equipo": equipo, "error": error, "nombre": nombre, "ciudad": ciudad,
             "categoria": categoria, "categorias": CATEGORIAS},
            status_code=400,
        )

    equipo.nombre = nombre
    equipo.categoria = categoria
    equipo.ciudad = ciudad
    if escudo and escudo.filename:  # solo cambia el escudo si subieron uno nuevo
        equipo.escudo = archivos.guardar_imagen(escudo, db)
    db.commit()
    return RedirectResponse("/equipos", status_code=303)


@router.post("/equipos/{equipo_id}/desactivar")
def desactivar_equipo(equipo_id: int, db: Session = Depends(get_db)):
    equipo = obtener_equipo(db, equipo_id)

    # Regla de negocio: no se desactiva un equipo con partidos pendientes
    pendientes = db.query(Partido).filter(
        Partido.activo == True,
        Partido.fecha >= date.today().isoformat(),
        or_(Partido.local_id == equipo_id, Partido.visitante_id == equipo_id),
    ).count()
    if pendientes:
        return RedirectResponse(
            "/equipos?error=No se puede desactivar: el equipo tiene partidos pendientes.",
            status_code=303,
        )

    equipo.activo = False
    for jugador in equipo.jugadores:  # sus jugadores también quedan inactivos
        jugador.activo = False
    db.commit()
    return RedirectResponse("/equipos", status_code=303)