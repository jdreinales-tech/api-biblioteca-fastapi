import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db import Base, get_db
from models import Usuario, Libro
from seguridad import encriptar_password
from main import app

# Base de datos SQLite en memoria exclusiva para pruebas ultra rápidas
SQLALCHEMY_TEST_URL = "sqlite://"
engine_test = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Le decimos a FastAPI que use la BD en memoria durante las pruebas
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def preparar_bd_en_memoria():
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)

    # Sembramos los datos iniciales de prueba
    db = TestingSessionLocal()
    db.add(Usuario(
        id=1,
        nombre="Juan",
        email="juan@ejemplo.com",
        password_hash=encriptar_password("123456"),
    ))
    db.add(Libro(
        id=1,
        titulo="Cien años de soledad",
        autor="Gabriel García Márquez",
        copias_disponibles=1,
    ))
    db.commit()
    db.close()

def obtener_headers_auth(email: str = "juan@ejemplo.com", password: str = "123456") -> dict:
    resp = client.post("/login", data={"username": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_listar_libros():
    respuesta = client.get("/libros")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert len(datos) == 1
    assert datos[0]["titulo"] == "Cien años de soledad"

def test_prestar_sin_token_da_401():
    respuesta = client.post("/prestamos", json={"libro_id": 1})
    assert respuesta.status_code == 401

def test_registro_login_y_prestamo_exitoso():
    resp_reg = client.post("/registro", json={
        "nombre": "Ana",
        "email": "ana@ejemplo.com",
        "password": "clave_segura_123"
    })
    assert resp_reg.status_code == 201

    headers = obtener_headers_auth("ana@ejemplo.com", "clave_segura_123")

    resp_libro = client.post("/libros", json={"titulo": "1984", "autor": "Orwell", "copias_disponibles": 2})
    assert resp_libro.status_code == 201
    libro_id = resp_libro.json()["id"]

    resp_prestamo = client.post("/prestamos", json={"libro_id": libro_id}, headers=headers)
    assert resp_prestamo.status_code == 201
    assert resp_prestamo.json()["mensaje"] == "Préstamo registrado exitosamente"

def test_prestar_libros_sin_copias_da_error_400():
    headers = obtener_headers_auth()

    primer_intento = client.post("/prestamos", json={"libro_id": 1}, headers=headers)
    assert primer_intento.status_code == 201

    respuesta_error = client.post("/prestamos", json={"libro_id": 1}, headers=headers)
    assert respuesta_error.status_code == 400
    assert "detail" in respuesta_error.json()
