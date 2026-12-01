from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from database import get_db
from plantillas import plantillas
from servicios import archivos
from tablas import Equipo, Jugador

router = APIRouter()

POSICIONES = ["Portero", "Defensa", "Mediocampista", "Delantero"]
MAX_JUGADORES = 15


def equipos_activos(db: Session):
    return db.query(Equipo).filter(Equipo.activo == True).order_by(Equipo.nombre).all()


def validar_jugador(db: Session, nombre: str, edad: int, equipo_id: int, foto: UploadFile | None) -> str | None:
    """Devuelve un mensaje de error, o None si todo está bien."""
    if len(nombre) < 3:
        return "El nombre debe tener al menos 3 caracteres."
    if edad < 10 or edad > 60:
        return "La edad debe estar entre 10 y 60 años."

    equipo = db.get(Equipo, equipo_id)
    if not equipo or not equipo.activo:
        return "Selecciona un equipo válido."

    activos = db.query(Jugador).filter(Jugador.equipo_id == equipo_id, Jugador.activo == True)
    if activos.count() >= MAX_JUGADORES:
        return f"Un equipo no puede tener más de {MAX_JUGADORES} jugadores."
    if activos.filter(Jugador.nombre.ilike(nombre)).first():
        return "Ese jugador ya está registrado en el equipo."

    if foto and foto.filename and not archivos.es_imagen_valida(foto):
        return "La foto debe ser una imagen PNG, JPG o WEBP."
    return None


@router.get("/jugadores")
def listar_jugadores(request: Request, q: str = "", equipo_id: str = "", db: Session = Depends(get_db)):
    consulta = db.query(Jugador).filter(Jugador.activo == True)
    if q:
        consulta = consulta.filter(Jugador.nombre.ilike(f"%{q}%"))
    if equipo_id.isdigit():
        consulta = consulta.filter(Jugador.equipo_id == int(equipo_id))
    return plantillas.TemplateResponse(
        request,
        "jugadores.html",
        {"jugadores": consulta.all(), "equipos": equipos_activos(db), "q": q, "equipo_id": equipo_id},
    )


@router.get("/jugadores/nuevo")
def formulario_jugador(request: Request, db: Session = Depends(get_db)):
    return plantillas.TemplateResponse(
        request, "jugador_form.html", {"equipos": equipos_activos(db), "posiciones": POSICIONES}
    )


@router.post("/jugadores/nuevo")
def crear_jugador(
    request: Request,
    nombre: str = Form(...),
    edad: int = Form(...),
    posicion: str = Form("Por definir"),
    equipo_id: int = Form(...),
    foto: UploadFile = File(None),
    db: Session = Depends(get_db),
):
    nombre = nombre.strip()

    error = validar_jugador(db, nombre, edad, equipo_id, foto)
    if error:
        return plantillas.TemplateResponse(
            request,
            "jugador_form.html",
            {"error": error, "nombre": nombre, "edad": edad, "equipos": equipos_activos(db), "posiciones": POSICIONES},
            status_code=400,
        )

    ruta = None
    if foto and foto.filename:
        ruta = archivos.guardar_imagen(foto)

    db.add(Jugador(nombre=nombre, edad=edad, posicion=posicion, equipo_id=equipo_id, foto=ruta))
    db.commit()
    return RedirectResponse("/jugadores", status_code=303)