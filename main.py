import jwt
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from db import get_db
from database import (
    crear_tablas,
    listar_libros_db,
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

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# --- ESQUEMAS PYDANTIC ---
class RegistroUsuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=6)

class SolicitudPrestamo(BaseModel):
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
def registrar_usuario(datos: RegistroUsuario, db: Session = Depends(get_db)):
    try:
        hash_clave = encriptar_password(datos.password)
        nuevo_id = registrar_usuario_db(db, datos.nombre, datos.email, hash_clave)
        return {"id": nuevo_id, "mensaje": "Usuario registrado exitosamente"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    usuario = obtener_usuario_por_email(db, form_data.username)
    if usuario is None or not verificar_password(form_data.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = crear_token_acceso(usuario_id=usuario.id)
    return {"access_token": token, "token_type": "bearer"}

# --- ENDPOINTS DE BIBLIOTECA ---
@app.get("/libros")
def listar_libros(db: Session = Depends(get_db)):
    libros = listar_libros_db(db)
    return [
        {"id": l.id, "titulo": l.titulo, "autor": l.autor, "copias_disponibles": l.copias_disponibles}
        for l in libros
    ]

@app.post("/libros", status_code=201)
def crear_libro(datos: CrearLibro, db: Session = Depends(get_db)):
    nuevo_id = crear_libro_db(db, datos.titulo, datos.autor, datos.copias_disponibles)
    return {"id": nuevo_id, "mensaje": "Libro creado exitosamente"}

@app.post("/prestamos", status_code=201)
def crear_prestamo(
    datos: SolicitudPrestamo,
    usuario_id: int = Depends(obtener_usuario_actual),
    db: Session = Depends(get_db),
):
    try:
        prestar_libro_db(db, usuario_id, datos.libro_id)
        return {"mensaje": "Préstamo registrado exitosamente"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except (LibroNoDisponibleError, LimitePrestamosError) as e:
        raise HTTPException(status_code=400, detail=str(e))
