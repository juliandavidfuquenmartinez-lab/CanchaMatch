from sqlalchemy import func
from sqlalchemy.orm import Session

from tablas import Equipo, Jugador, Partido


def _sumar(fila: dict, goles_favor: int, goles_contra: int):
    fila["pj"] += 1
    fila["gf"] += goles_favor
    fila["gc"] += goles_contra
    if goles_favor > goles_contra:
        fila["g"] += 1
        fila["pts"] += 3
    elif goles_favor == goles_contra:
        fila["e"] += 1
        fila["pts"] += 1
    else:
        fila["p"] += 1


def tabla_posiciones(db: Session) -> list[dict]:
    """Tabla de posiciones: 3 puntos por victoria, 1 por empate."""
    tabla = {
        e.id: {"equipo": e.nombre, "pj": 0, "g": 0, "e": 0, "p": 0, "gf": 0, "gc": 0, "pts": 0}
        for e in db.query(Equipo).filter(Equipo.activo == True)
    }
    jugados = db.query(Partido).filter(Partido.activo == True, Partido.goles_local.isnot(None)).all()

    for p in jugados:
        if p.local_id in tabla:
            _sumar(tabla[p.local_id], p.goles_local, p.goles_visitante)
        if p.visitante_id in tabla:
            _sumar(tabla[p.visitante_id], p.goles_visitante, p.goles_local)

    filas = list(tabla.values())
    for fila in filas:
        fila["dg"] = fila["gf"] - fila["gc"]
    filas.sort(key=lambda f: (f["pts"], f["dg"], f["gf"]), reverse=True)
    return filas


def jugadores_por_posicion(db: Session) -> list[dict]:
    filas = (
        db.query(Jugador.posicion, func.count(Jugador.id))
        .filter(Jugador.activo == True)
        .group_by(Jugador.posicion)
        .all()
    )
    return [{"posicion": posicion, "total": total} for posicion, total in filas]