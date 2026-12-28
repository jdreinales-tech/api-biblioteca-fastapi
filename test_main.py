import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db import Base, get_db
from models import Usuario, Libro
from seguridad import encriptar_password
from main import app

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

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def preparar_bd_en_memoria():
    Base.metadata.drop_all(bind=engine_test)
    Base.metadata.create_all(bind=engine_test)

    db = TestingSessionLocal()
    # Usuario 1 es ADMIN
    db.add(Usuario(
        id=1,
        nombre="Juan",
        email="juan@ejemplo.com",
        password_hash=encriptar_password("123456"),
        rol="admin",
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

def test_listar_y_filtrar_libros():
    # Sin filtro devuelve el libro inicial
    respuesta = client.get("/libros")
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 1

    # Filtro sin coincidencias devuelve 200 y lista vacía
    sin_resultados = client.get("/libros?buscar=comic")
    assert sin_resultados.status_code == 200
    assert sin_resultados.json() == []

def test_lector_no_puede_crear_libro_da_403():
    # Registramos una usuaria nueva (por defecto es 'lector')
    client.post("/registro", json={
        "nombre": "Ana",
        "email": "ana@ejemplo.com",
        "password": "clave_segura_123"
    })
    headers_lector = obtener_headers_auth("ana@ejemplo.com", "clave_segura_123")

    resp = client.post("/libros", json={"titulo": "1984", "autor": "Orwell", "copias_disponibles": 2}, headers=headers_lector)
    assert resp.status_code == 403

def test_admin_crea_libro_y_lector_lo_pide_prestado():
    headers_admin = obtener_headers_auth("juan@ejemplo.com", "123456")

    resp_libro = client.post("/libros", json={"titulo": "1984", "autor": "Orwell", "copias_disponibles": 2}, headers=headers_admin)
    assert resp_libro.status_code == 201
    libro_id = resp_libro.json()["id"]

    # Registramos a Ana y ella sí puede pedir el libro prestado
    client.post("/registro", json={"nombre": "Ana", "email": "ana@ejemplo.com", "password": "clave_segura_123"})
    headers_lector = obtener_headers_auth("ana@ejemplo.com", "clave_segura_123")

    resp_prestamo = client.post("/prestamos", json={"libro_id": libro_id}, headers=headers_lector)
    assert resp_prestamo.status_code == 201
