from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from database import get_db
from tablas import Imagen

router = APIRouter()


@router.get("/imagenes/{imagen_id}")
def ver_imagen(imagen_id: int, db: Session = Depends(get_db)):
    imagen = db.get(Imagen, imagen_id)
    if not imagen:
        raise HTTPException(status_code=404, detail="Imagen no encontrada.")
    return Response(
        content=imagen.contenido,
        media_type=imagen.tipo,
        headers={"Cache-Control": "public, max-age=86400"},
    )