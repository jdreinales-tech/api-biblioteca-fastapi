import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import database

from database import (
    crear_tablas,
    prestar_libro_db,
    crear_libro_db,
    LibroNoDisponibleError,
    LimitePrestamosError,
)


app = FastAPI(title="API Biblioteca ADSO")

# Aseguramos que las tablas existan al arrancar la API
crear_tablas()

# Modelo Pydantic: valida automáticamente el JSON que envía el usuario
class SolicitudPrestamo(BaseModel):
    usuario_id: int
    libro_id: int

class CrearLibro(BaseModel):
    titulo: str = Field(min_length=1, max_length=150)
    autor: str = Field(min_length=1, max_length=100)
    copias_disponibles: int = Field(gt=0, description="Debe ser mayor a 0")

@app.get("/libros")
def listar_libros():
    conn = sqlite3.connect(database.DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, autor, copias_disponibles FROM libros")
    filas = cursor.fetchall()
    conn.close()

    return [
        {"id": f[0], "titulo": f[1], "autor": f[2], "copias_disponibles": f[3]}
        for f in filas
    ]

@app.post("/libros", status_code=201)
def crear_libro(datos: CrearLibro):
    nuevo_id = crear_libro_db(datos.titulo, datos.autor, datos.copias_disponibles)
    return {"id": nuevo_id, "mensaje": "Libro creado exitosamente"}

@app.post("/prestamos", status_code=201)
def crear_prestamo(datos: SolicitudPrestamo):
    try:
        prestar_libro_db(datos.usuario_id, datos.libro_id)
        return{"mensaje": "Préstamo registrado exitosamente"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (LibroNoDisponibleError, LimitePrestamosError) as e:
        raise HTTPException(status_code=400, detail=str(e)) 