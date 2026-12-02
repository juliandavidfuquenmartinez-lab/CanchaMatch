import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./canchamatch.db")

# Render entrega "postgres://..." y SQLAlchemy necesita "postgresql://..."
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

TIPOS_IMAGEN = ("image/png", "image/jpeg", "image/webp")
TAMANO_MAX_IMAGEN = 2 * 1024 * 1024  # 2 MB