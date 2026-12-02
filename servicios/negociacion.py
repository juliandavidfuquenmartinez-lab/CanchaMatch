from fastapi import Request


def quiere_json(request: Request) -> bool:
    """True si el cliente pide JSON: por ?formato=json o por el encabezado Accept."""
    if request.query_params.get("formato") == "json":
        return True
    accept = request.headers.get("accept", "")
    return "application/json" in accept and "text/html" not in accept


def equipo_a_dict(equipo) -> dict:
    return {
        "id": equipo.id,
        "nombre": equipo.nombre,
        "categoria": equipo.categoria,
        "ciudad": equipo.ciudad,
        "escudo": equipo.escudo,
        "total_jugadores": equipo.total_jugadores,
    }


def jugador_a_dict(jugador) -> dict:
    return {
        "id": jugador.id,
        "nombre": jugador.nombre,
        "posicion": jugador.posicion,
        "edad": jugador.edad,
        "foto": jugador.foto,
        "equipo_id": jugador.equipo_id,
        "equipo": jugador.equipo.nombre,
    }


def partido_a_dict(partido) -> dict:
    return {
        "id": partido.id,
        "local": partido.local.nombre,
        "visitante": partido.visitante.nombre,
        "fecha": partido.fecha,
        "ubicacion": partido.ubicacion,
        "goles_local": partido.goles_local,
        "goles_visitante": partido.goles_visitante,
        "jugado": partido.goles_local is not None,
    }