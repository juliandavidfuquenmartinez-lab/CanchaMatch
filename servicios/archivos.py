from fastapi import UploadFile
from sqlalchemy.orm import Session

from config import TAMANO_MAX_IMAGEN, TIPOS_IMAGEN
from tablas import Imagen


def es_imagen_valida(archivo: UploadFile) -> bool:
    """Valida el tipo y que no pese más de 2 MB."""
    if archivo.content_type not in TIPOS_IMAGEN:
        return False
    archivo.file.seek(0, 2)          # ir al final para medir el tamaño
    tamano = archivo.file.tell()
    archivo.file.seek(0)             # volver al inicio
    return tamano <= TAMANO_MAX_IMAGEN


def guardar_imagen(archivo: UploadFile, db: Session) -> str:
    """Guarda la imagen en la base de datos y devuelve la ruta para mostrarla."""
    imagen = Imagen(contenido=archivo.file.read(), tipo=archivo.content_type)
    db.add(imagen)
    db.flush()  # asigna el id sin cerrar la transacción
    return f"/imagenes/{imagen.id}"