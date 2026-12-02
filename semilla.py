"""Carga datos de ejemplo. Se ejecuta sola al iniciar la app si la base está vacía."""
import random
from datetime import date, timedelta

import tablas  # noqa: F401  (registra las tablas)
from database import Base, SessionLocal, engine
from tablas import Equipo, Jugador, Partido

random.seed(7)  # con la misma semilla salen siempre los mismos datos

EQUIPOS = [
    ("Los Halcones FC", "Amateur", "Bogotá"),
    ("Deportivo Chapinero", "Amateur", "Bogotá"),
    ("Atlético Usaquén", "Amateur", "Bogotá"),
    ("Real Kennedy", "Juvenil", "Bogotá"),
    ("Juventud Suba", "Juvenil", "Bogotá"),
    ("Club Teusaquillo", "Veteranos", "Bogotá"),
]

NOMBRES = [
    "Andrés Camilo Rojas", "Juan Sebastián Pardo", "Santiago Ramírez Gil",
    "Camilo Andrés Torres", "Daniel Felipe Mora", "Julián David Castro",
    "Mateo Alejandro Vargas", "Sebastián Quintero", "Nicolás Herrera Díaz",
    "Felipe Cardona", "Esteban Ospina", "David Alejandro Reyes",
    "Carlos Eduardo Linares", "Miguel Ángel Suárez", "Jhon Fredy Ortiz",
    "Brayan Stiven Gómez", "Cristian Camilo Peña", "Óscar Iván Beltrán",
    "Héctor Fabio Rincón", "Wilmer Alexander Cruz", "Luis Fernando Mejía",
    "Kevin Santiago Duarte", "Alejandro Montoya", "Samuel Esteban Ruiz",
    "Jorge Iván Acosta", "Pedro Pablo Salazar", "Diego Armando León",
    "Mauricio Rivera", "Fabián Orlando Niño", "Ricardo Andrés Bernal",
]

POSICIONES = ["Portero", "Defensa", "Defensa", "Mediocampista", "Delantero"]

CANCHAS = [
    "Cancha Parque Simón Bolívar", "Cancha El Salitre", "Cancha Parque El Tunal",
    "Cancha Parque de los Novios", "Cancha Ciudad Montes",
]


def rango_edad(categoria):
    return {"Juvenil": (15, 19), "Veteranos": (35, 45)}.get(categoria, (20, 32))


def jornadas(ids):
    """Todos contra todos: cada equipo juega una vez por jornada."""
    n = len(ids)
    lista = ids[:]
    rondas = []
    for _ in range(n - 1):
        rondas.append([(lista[i], lista[n - 1 - i]) for i in range(n // 2)])
        lista = [lista[0]] + [lista[-1]] + lista[1:-1]
    return rondas


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(Equipo).count() > 0:
        print("La base de datos ya tiene datos; no se carga nada.")
        db.close()
        return

    equipos = [Equipo(nombre=n, categoria=c, ciudad=ci) for n, c, ci in EQUIPOS]
    db.add_all(equipos)
    db.flush()  # asigna los ids

    nombres = iter(NOMBRES)
    for equipo in equipos:
        minimo, maximo = rango_edad(equipo.categoria)
        for posicion in POSICIONES:
            db.add(Jugador(nombre=next(nombres), edad=random.randint(minimo, maximo),
                           posicion=posicion, equipo_id=equipo.id))

    inicio = date(2026, 11, 7)
    for numero, ronda in enumerate(jornadas([e.id for e in equipos])):
        fecha = inicio + timedelta(weeks=numero)
        jugada = fecha < date.today()
        for local, visitante in ronda:
            db.add(Partido(
                local_id=local, visitante_id=visitante,
                fecha=fecha.isoformat(), ubicacion=random.choice(CANCHAS),
                goles_local=random.randint(0, 4) if jugada else None,
                goles_visitante=random.randint(0, 4) if jugada else None,
            ))

    db.commit()
    db.close()
    print("Datos de ejemplo cargados.")


if __name__ == "__main__":
    main()