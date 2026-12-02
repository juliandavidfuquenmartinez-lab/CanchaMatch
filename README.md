#  CanchaMatch

Plataforma web para organizar equipos, jugadores y partidos de fútbol amateur.

| | |
|---|---|
| **Estudiante** | Julian David Fuquen Martoinez · Código 670001523 |
| **Curso** | Desarrollo de Software · Proyecto Integrador 2026-1 |
| **Tema** | Gestión de torneos de fútbol amateur |
| **Objetivo** | Permitir registrar equipos y jugadores, programar partidos, guardar resultados y consultar estadísticas como la tabla de posiciones. |
| **Repositorio** | https://github.com/juliandavidfuquenmartinez-lab/CanchaMatch |
| **Despliegue** | https://canchamatch.onrender.com/ |

> El plan gratuito de Render duerme el servicio tras 15 minutos sin visitas. La primera carga puede tardar cerca de un minuto.

---

## 1. Tecnologías

| Capa | Tecnología |
|---|---|
| Backend | FastAPI + Uvicorn |
| Base de datos | PostgreSQL en producción · SQLite en desarrollo |
| ORM | SQLAlchemy 2 |
| Vistas | Plantillas Jinja2 (HTML) + CSS propio |
| Gráficas | Chart.js |
| Despliegue | Render (servicio web + base PostgreSQL) |
| Control de versiones | Git y GitHub |

---

## 2. Funcionalidades

- CRUD completo de **equipos**, **jugadores** y **partidos** desde formularios HTML.
- **Multimedia:** escudo del equipo y foto del jugador, guardados en la base de datos.
- **Buscadores:** buscador en el navbar (equipos), y búsqueda con filtro por equipo en jugadores.
- **Dashboard** con indicadores, tabla de posiciones y gráficas.
- **Validaciones** en el navegador (atributos HTML) y en el servidor (reglas de negocio).
- **Borrado lógico:** los registros se desactivan, no se eliminan, para conservar las relaciones.
- **Datos de ejemplo** coherentes que se cargan solos cuando la base está vacía.
- **Negociación de contenido:** las listas y el dashboard responden HTML o JSON según el cliente (encabezado `Accept` o `?formato=json`).
- Documentación automática de FastAPI en `/docs`.

---

## 3. Modelos y relaciones

### Diagrama de clases

```mermaid
classDiagram
    class Equipo {
        +int id
        +str nombre
        +str categoria
        +str ciudad
        +str escudo
        +bool activo
    }
    class Jugador {
        +int id
        +str nombre
        +str posicion
        +int edad
        +str foto
        +bool activo
        +int equipo_id
    }
    class Partido {
        +int id
        +int local_id
        +int visitante_id
        +str fecha
        +str ubicacion
        +int goles_local
        +int goles_visitante
        +bool activo
    }
    class Imagen {
        +int id
        +bytes contenido
        +str tipo
    }
    Equipo "1" --> "0..*" Jugador : tiene
    Equipo "1" --> "0..*" Partido : juega como local
    Equipo "1" --> "0..*" Partido : juega como visitante
    Equipo ..> Imagen : escudo
    Jugador ..> Imagen : foto
```

### Diagrama entidad-relación

```mermaid
erDiagram
    EQUIPOS ||--o{ JUGADORES : tiene
    EQUIPOS ||--o{ PARTIDOS : "local"
    EQUIPOS ||--o{ PARTIDOS : "visitante"

    EQUIPOS {
        int id PK
        string nombre UK
        string categoria
        string ciudad
        string escudo
        bool activo
    }
    JUGADORES {
        int id PK
        string nombre
        string posicion
        int edad
        string foto
        bool activo
        int equipo_id FK
    }
    PARTIDOS {
        int id PK
        int local_id FK
        int visitante_id FK
        string fecha
        string ubicacion
        int goles_local
        int goles_visitante
        bool activo
    }
    IMAGENES {
        int id PK
        blob contenido
        string tipo
    }
```

`escudo` y `foto` guardan la ruta `/imagenes/{id}`, que apunta a la tabla `IMAGENES`.

---

## 4. Reglas de negocio

**Equipos**
- El nombre tiene al menos 2 caracteres y no puede repetirse (sin distinguir mayúsculas).
- El escudo es opcional: PNG, JPG o WEBP de máximo 2 MB.
- No se puede desactivar un equipo con partidos pendientes.
- Al desactivar un equipo, sus jugadores también quedan inactivos.

**Jugadores**
- El nombre tiene al menos 3 caracteres y la edad está entre 10 y 60 años.
- Debe pertenecer a un equipo activo.
- Un equipo no puede tener más de 15 jugadores activos.
- No puede haber dos jugadores con el mismo nombre en un mismo equipo.

**Partidos**
- Un equipo no puede jugar contra sí mismo.
- Ambos equipos deben estar activos y la fecha debe ser válida.
- Un equipo no puede tener dos partidos el mismo día.
- No se registra el resultado de un partido que aún no se juega, ni goles negativos.
- Un partido con resultado ya no se puede editar, solo desactivar.

**Estadísticas**
- Tabla de posiciones: 3 puntos por victoria, 1 por empate y 0 por derrota. Se ordena por puntos, diferencia de goles y goles a favor.

---

## 5. Endpoints

Los GET de listas y del dashboard responden HTML a los navegadores y JSON a clientes que envían `Accept: application/json` (o `?formato=json`). La documentación interactiva está en `/docs`.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/` | Redirige al dashboard |
| GET | `/dashboard` | Indicadores, tabla de posiciones y gráficas |
| GET | `/equipos` | Lista de equipos (`?q=` para buscar) |
| GET · POST | `/equipos/nuevo` | Formulario y creación de equipo |
| GET · POST | `/equipos/{id}/editar` | Formulario y edición de equipo |
| POST | `/equipos/{id}/desactivar` | Desactiva un equipo |
| GET | `/jugadores` | Lista de jugadores (`?q=` y `?equipo_id=`) |
| GET · POST | `/jugadores/nuevo` | Formulario y creación de jugador |
| GET · POST | `/jugadores/{id}/editar` | Formulario y edición de jugador |
| POST | `/jugadores/{id}/desactivar` | Desactiva un jugador |
| GET | `/partidos` | Lista de partidos con marcador |
| GET · POST | `/partidos/nuevo` | Formulario y programación de partido |
| GET · POST | `/partidos/{id}/editar` | Formulario y edición de partido |
| POST | `/partidos/{id}/resultado` | Registra el marcador |
| POST | `/partidos/{id}/desactivar` | Desactiva un partido |
| GET | `/imagenes/{id}` | Devuelve la imagen guardada |

---

## 6. Diagrama de actividades

Flujo para programar un partido, con sus validaciones:

```mermaid
flowchart TD
    A([Inicio]) --> B[El usuario llena el formulario del partido]
    B --> C{¿Local y visitante son distintos?}
    C -- No --> E[Mostrar mensaje de error]
    C -- Sí --> D{¿Ambos equipos están activos?}
    D -- No --> E
    D -- Sí --> F{¿Fecha válida y ubicación de 3+ caracteres?}
    F -- No --> E
    F -- Sí --> G{¿Algún equipo ya juega ese día?}
    G -- Sí --> E
    G -- No --> H[Guardar el partido en la base de datos]
    H --> I[Redirigir al listado de partidos]
    I --> J([Fin])
    E --> B
```

---

## 7. Diagrama de despliegue

```mermaid
flowchart LR
    U["Usuario<br/>navegador o celular"] -->|HTTPS| W["Render · Web Service<br/>FastAPI + Uvicorn"]
    W -->|SQLAlchemy| D[("Render · PostgreSQL")]
    G["GitHub<br/>repositorio"] -->|"git push<br/>despliegue automático"| W
```

Variable de entorno requerida en producción: `DATABASE_URL` (URL interna de la base PostgreSQL).

---

## 8. Estructura del proyecto

```
CanchaMatch/
├── main.py               # Punto de entrada: crea la app y registra las rutas
├── config.py             # Constantes y variable DATABASE_URL
├── database.py           # Conexión y sesión de SQLAlchemy
├── tablas.py             # Modelos de la base de datos
├── plantillas.py         # Configuración de Jinja2
├── semilla.py            # Datos de ejemplo
├── exceptions.py         # Manejo uniforme de errores
├── schemas.py            # Modelos Pydantic heredados del MVP
├── requirements.txt
├── routers/
│   ├── dashboard.py
│   ├── equipos.py
│   ├── jugadores.py
│   ├── partidos.py
│   └── imagenes.py
├── servicios/
│   ├── archivos.py       # Validación y guardado de imágenes
│   └── estadisticas.py   # Tabla de posiciones y conteos
├── templates/            # Vistas HTML (Jinja2)
└── static/css/estilos.css
```

---

## 9. Ejecutar en local

```bash
git clone https://github.com/juliandavidfuquenmartinez-lab/CanchaMatch.git
cd CanchaMatch

python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux o macOS

pip install -r requirements.txt
uvicorn main:app --reload
```

Abrir `http://127.0.0.1:8000`. En local se usa SQLite (`canchamatch.db`) y los datos de ejemplo se cargan al primer arranque.

---

## 10. Despliegue en Render

1. Crear una base **PostgreSQL** (plan Free) y copiar su *Internal Database URL*.
2. Crear un **Web Service** conectado a este repositorio, rama `main`.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Variable de entorno `DATABASE_URL` con la URL interna de la base.

Cada `git push` a `main` redespliega automáticamente.

---

## 11. Mejoras futuras

El desarrollo de software siempre admite mejoras. Las siguientes quedan como siguientes iteraciones:

- Endpoints JSON también para crear, editar y desactivar (hoy solo las consultas responden JSON).
- Buscador general que consulte equipos, jugadores y partidos a la vez.
- Autenticación de usuarios y roles (organizador y público).
- Calendario de partidos y notificaciones.
- Paginación en los listados.