from fastapi import FastAPI
from routers import equipos, jugadores, partidos
from exceptions import registrar_excepciones

app = FastAPI(title="CanchaMatch MVP")
registrar_excepciones(app)
app.include_router(equipos.router)
app.include_router(jugadores.router)
app.include_router(partidos.router)

@app.get("/")
def inicio():
    return {"mensaje": "CanchaMatch funcionando", "documentacion": "/docs"}
