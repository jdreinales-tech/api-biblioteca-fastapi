import sqlite3
import jwt
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
import database

from database import (
    crear_tablas,
    prestar_libro_db,
    crear_libro_db,
    registrar_usuario_db,
    obtener_usuario_por_email,
    LibroNoDisponibleError,
    LimitePrestamosError,
)
from seguridad import (
    encriptar_password,
    verificar_password,
    crear_token_acceso,
    verificar_token_acceso,
)

app = FastAPI(title="API Biblioteca ADSO")
crear_tablas()

# Le dice a FastAPI cuál es la ruta donde el usuario obtiene su token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --- ESQUEMAS PYDANTIC ---
class RegistroUsuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=6)

class SolicitudPrestamo(BaseModel):
    # ¡Fíjate! Ya NO pedimos usuario_id aquí, porque lo sacaremos del Token JWT
    libro_id: int

class CrearLibro(BaseModel):
    titulo: str = Field(min_length=1, max_length=150)
    autor: str = Field(min_length=1, max_length=100)
    copias_disponibles: int = Field(gt=0, description="Debe ser mayor a 0")

# --- DEPENDENCIA DE SEGURIDAD ---
def obtener_usuario_actual(token: str = Depends(oauth2_scheme)) -> int:
    try:
        return verificar_token_acceso(token)
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="El token ha expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
            headers={"WWW-Authenticate": "Bearer"},
        )

# --- ENDPOINTS DE AUTENTICACIÓN ---
@app.post("/registro", status_code=201)
def registrar_usuario(datos: RegistroUsuario):
    try:
        hash_clave = encriptar_password(datos.password)
        nuevo_id = registrar_usuario_db(datos.nombre, datos.email, hash_clave)
        return {"id": nuevo_id, "mensaje": "Usuario registrado exitosamente"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Nota: En el estándar OAuth2 de Swagger, el campo se llama 'username' (ahí irá el email)
    usuario = obtener_usuario_por_email(form_data.username)
    if usuario is None or not verificar_password(form_data.password, usuario[3]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = crear_token_acceso(usuario_id=usuario[0])
    return {"access_token": token, "token_type": "bearer"}

# --- ENDPOINTS DE BIBLIOTECA ---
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
def crear_prestamo(
    datos: SolicitudPrestamo,
    usuario_id: int = Depends(obtener_usuario_actual)
):
    try:
        prestar_libro_db(usuario_id, datos.libro_id)
        return {"mensaje": "Préstamo registrado exitosamente"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (LibroNoDisponibleError, LimitePrestamosError) as e:
        raise HTTPException(status_code=400, detail=str(e))
