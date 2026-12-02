"""CanchaMatch - punto de entrada de la aplicación."""
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

import semilla
import tablas  # noqa: F401  (registra las tablas antes de crearlas)
from database import Base, engine
from exceptions import registrar_excepciones
from routers import dashboard, equipos, imagenes, jugadores, partidos

# 1. Crear tablas y cargar datos de ejemplo si la base está vacía
Base.metadata.create_all(bind=engine)
semilla.main()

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
app.include_router(imagenes.router)


@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/dashboard")