"""CanchaMatch - punto de entrada de la aplicación."""
import os

from fastapi import FastAPI

import tablas  # noqa: F401  (registra las tablas antes de crearlas)
from config import CARPETA_UPLOADS
from database import Base, engine
from exceptions import registrar_excepciones

os.makedirs(CARPETA_UPLOADS, exist_ok=True)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CanchaMatch")
registrar_excepciones(app)


@app.get("/")
def inicio():
    return {"mensaje": "CanchaMatch funcionando", "documentacion": "/docs"}