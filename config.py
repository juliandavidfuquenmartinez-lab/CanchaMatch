import os

# En la PC usa SQLite; en el despliegue se cambia con una variable de entorno
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./canchamatch.db")

CARPETA_UPLOADS = "static/uploads"
TIPOS_IMAGEN = ("image/png", "image/jpeg", "image/webp")