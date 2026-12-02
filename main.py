"""CanchaMatch - punto de entrada de la aplicación."""
import os

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

import tablas  # noqa: F401  (registra las tablas antes de crearlas)
from config import CARPETA_UPLOADS
from database import Base, engine
from exceptions import registrar_excepciones
from routers import dashboard, equipos, jugadores, partidos

# 1. Preparar carpeta de imágenes y base de datos
os.makedirs(CARPETA_UPLOADS, exist_ok=True)
Base.metadata.create_all(bind=engine)

# 2. Crear la aplicación
app = FastAPI(title="CanchaMatch")

# 3. Configuración general
registrar_excepciones(app)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 4. Rutas
app.include_router(dashboard.router)
app.include_router(equipos.router)
app.include_router(jugadores.router)
app.include_router(partidos.router)

@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/dashboard")