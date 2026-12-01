from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

def registrar_excepciones(app: FastAPI):
    @app.exception_handler(HTTPException)
    async def error_http(request: Request, exc: HTTPException):
        return JSONResponse(status_code=exc.status_code, content={
            "error": True, "mensaje": str(exc.detail), "ruta": request.url.path
        })

    @app.exception_handler(RequestValidationError)
    async def error_datos(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={
            "error": True, "mensaje": "Datos incorrectos. Revisa los campos enviados.",
            "ruta": request.url.path
        })
