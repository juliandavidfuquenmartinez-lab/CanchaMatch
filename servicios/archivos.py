import os
import shutil
import uuid

from fastapi import UploadFile

from config import CARPETA_UPLOADS, TIPOS_IMAGEN


def es_imagen_valida(archivo: UploadFile) -> bool:
    return archivo.content_type in TIPOS_IMAGEN


def guardar_imagen(archivo: UploadFile) -> str:
    """Guarda la imagen con un nombre único y devuelve su ruta relativa."""
    os.makedirs(CARPETA_UPLOADS, exist_ok=True)
    extension = os.path.splitext(archivo.filename)[1]
    nombre = f"{uuid.uuid4().hex}{extension}"
    with open(os.path.join(CARPETA_UPLOADS, nombre), "wb") as destino:
        shutil.copyfileobj(archivo.file, destino)
    return f"uploads/{nombre}"