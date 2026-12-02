import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./canchamatch.db")

# Render entrega "postgres://..." o "postgresql://...".
# Se indica el driver psycopg2 para que SQLAlchemy use el que instalamos.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg2://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

TIPOS_IMAGEN = ("image/png", "image/jpeg", "image/webp")
TAMANO_MAX_IMAGEN = 2 * 1024 * 1024  # 2 MB