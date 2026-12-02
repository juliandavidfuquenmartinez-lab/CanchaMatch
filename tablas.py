from sqlalchemy import Boolean, Column, ForeignKey, Integer, LargeBinary, String
from sqlalchemy.orm import relationship

from database import Base


class Equipo(Base):
    __tablename__ = "equipos"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(80), unique=True, nullable=False)
    categoria = Column(String(40), default="Amateur")
    ciudad = Column(String(60), default="Bogotá")
    escudo = Column(String(200))  # ruta de la imagen
    activo = Column(Boolean, default=True)
    jugadores = relationship("Jugador", back_populates="equipo")
    @property
    def total_jugadores(self):
        return sum(1 for j in self.jugadores if j.activo)


class Jugador(Base):
    __tablename__ = "jugadores"
    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    posicion = Column(String(40), default="Por definir")
    edad = Column(Integer, nullable=False)
    foto = Column(String(200))
    activo = Column(Boolean, default=True)
    equipo_id = Column(Integer, ForeignKey("equipos.id"))
    equipo = relationship("Equipo", back_populates="jugadores")


class Partido(Base):
    __tablename__ = "partidos"
    id = Column(Integer, primary_key=True)
    local_id = Column(Integer, ForeignKey("equipos.id"), nullable=False)
    visitante_id = Column(Integer, ForeignKey("equipos.id"), nullable=False)
    fecha = Column(String(20), nullable=False)
    ubicacion = Column(String(120), nullable=False)
    goles_local = Column(Integer)
    goles_visitante = Column(Integer)
    activo = Column(Boolean, default=True)
    local = relationship("Equipo", foreign_keys=[local_id])
    visitante = relationship("Equipo", foreign_keys=[visitante_id])

class Imagen(Base):
    __tablename__ = "imagenes"
    id = Column(Integer, primary_key=True)
    contenido = Column(LargeBinary, nullable=False)
    tipo = Column(String(30), nullable=False)