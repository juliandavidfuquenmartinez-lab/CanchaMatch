from datetime import date

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from plantillas import plantillas
from tablas import Equipo, Partido
from servicios.negociacion import partido_a_dict, quiere_json
router = APIRouter()


def equipos_activos(db: Session):
    return db.query(Equipo).filter(Equipo.activo == True).order_by(Equipo.nombre).all()


def validar_partido(db: Session, local_id: int, visitante_id: int, fecha: str, ubicacion: str,
                    partido_id: int | None = None) -> str | None:
    """Devuelve un mensaje de error, o None si todo está bien."""
    if local_id == visitante_id:
        return "Un equipo no puede jugar contra sí mismo."

    for equipo_id in (local_id, visitante_id):
        equipo = db.get(Equipo, equipo_id)
        if not equipo or not equipo.activo:
            return "Selecciona equipos válidos."

    try:
        date.fromisoformat(fecha)
    except ValueError:
        return "La fecha no es válida."

    if len(ubicacion) < 3:
        return "La ubicación debe tener al menos 3 caracteres."

    ids = [local_id, visitante_id]
    ocupado = db.query(Partido).filter(
        Partido.activo == True,
        Partido.fecha == fecha,
        or_(Partido.local_id.in_(ids), Partido.visitante_id.in_(ids)),
    )
    if partido_id:  # al editar, el partido no choca consigo mismo
        ocupado = ocupado.filter(Partido.id != partido_id)
    if ocupado.first():
        return "Uno de los equipos ya tiene un partido ese día."
    return None


@router.get("/partidos")
def listar_partidos(request: Request, db: Session = Depends(get_db)):
    partidos = db.query(Partido).filter(Partido.activo == True).order_by(Partido.fecha.desc()).all()

    if quiere_json(request):
        return [partido_a_dict(p) for p in partidos]
    return plantillas.TemplateResponse(request, "partidos.html", {"partidos": partidos})


@router.get("/partidos/nuevo")
def formulario_partido(request: Request, db: Session = Depends(get_db)):
    return plantillas.TemplateResponse(request, "partido_form.html", {"equipos": equipos_activos(db)})


@router.post("/partidos/nuevo")
def crear_partido(
    request: Request,
    local_id: int = Form(...),
    visitante_id: int = Form(...),
    fecha: str = Form(...),
    ubicacion: str = Form(...),
    db: Session = Depends(get_db),
):
    ubicacion = ubicacion.strip()

    error = validar_partido(db, local_id, visitante_id, fecha, ubicacion)
    if error:
        return plantillas.TemplateResponse(
            request,
            "partido_form.html",
            {"error": error, "fecha": fecha, "ubicacion": ubicacion, "equipos": equipos_activos(db)},
            status_code=400,
        )

    db.add(Partido(local_id=local_id, visitante_id=visitante_id, fecha=fecha, ubicacion=ubicacion))
    db.commit()
    return RedirectResponse("/partidos", status_code=303)


@router.post("/partidos/{partido_id}/resultado")
def registrar_resultado(
    partido_id: int,
    goles_local: int = Form(...),
    goles_visitante: int = Form(...),
    db: Session = Depends(get_db),
):
    partido = db.get(Partido, partido_id)
    if not partido or not partido.activo:
        raise HTTPException(status_code=404, detail="Partido no encontrado.")
    if goles_local < 0 or goles_visitante < 0:
        raise HTTPException(status_code=400, detail="Los goles no pueden ser negativos.")
    if date.fromisoformat(partido.fecha) > date.today():
        raise HTTPException(status_code=400, detail="No se puede registrar el resultado de un partido que aún no se juega.")

    partido.goles_local = goles_local
    partido.goles_visitante = goles_visitante
    db.commit()
    return RedirectResponse("/partidos", status_code=303)

def obtener_partido(db: Session, partido_id: int) -> Partido:
    partido = db.get(Partido, partido_id)
    if not partido or not partido.activo:
        raise HTTPException(status_code=404, detail="Partido no encontrado.")
    if partido.goles_local is not None:
        raise HTTPException(status_code=400, detail="Un partido con resultado ya no se puede modificar.")
    return partido


@router.get("/partidos/{partido_id}/editar")
def formulario_editar_partido(request: Request, partido_id: int, db: Session = Depends(get_db)):
    partido = obtener_partido(db, partido_id)
    return plantillas.TemplateResponse(
        request,
        "partido_form.html",
        {"partido": partido, "local_id": partido.local_id, "visitante_id": partido.visitante_id,
         "fecha": partido.fecha, "ubicacion": partido.ubicacion, "equipos": equipos_activos(db)},
    )


@router.post("/partidos/{partido_id}/editar")
def editar_partido(
    request: Request,
    partido_id: int,
    local_id: int = Form(...),
    visitante_id: int = Form(...),
    fecha: str = Form(...),
    ubicacion: str = Form(...),
    db: Session = Depends(get_db),
):
    partido = obtener_partido(db, partido_id)
    ubicacion = ubicacion.strip()

    error = validar_partido(db, local_id, visitante_id, fecha, ubicacion, partido_id)
    if error:
        return plantillas.TemplateResponse(
            request,
            "partido_form.html",
            {"partido": partido, "error": error, "local_id": local_id, "visitante_id": visitante_id,
             "fecha": fecha, "ubicacion": ubicacion, "equipos": equipos_activos(db)},
            status_code=400,
        )

    partido.local_id = local_id
    partido.visitante_id = visitante_id
    partido.fecha = fecha
    partido.ubicacion = ubicacion
    db.commit()
    return RedirectResponse("/partidos", status_code=303)


@router.post("/partidos/{partido_id}/desactivar")
def desactivar_partido(partido_id: int, db: Session = Depends(get_db)):
    partido = db.get(Partido, partido_id)
    if not partido or not partido.activo:
        raise HTTPException(status_code=404, detail="Partido no encontrado.")
    partido.activo = False
    db.commit()
    return RedirectResponse("/partidos", status_code=303)