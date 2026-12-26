import pytest
from fastapi.testclient import TestClient
import database
from main import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def db_temporal(tmp_path, monkeypatch):
    ruta_test = tmp_path / "test_biblioteca.db"
    monkeypatch.setattr(database, "DB_PATH", ruta_test)
    database.crear_tablas()

# Helper para iniciar sesión en los tests y obtener la cabecera Authorization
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
    # 1. Registramos un usuario nuevo
    resp_reg = client.post("/registro", json={
        "nombre": "Ana",
        "email": "ana@ejemplo.com",
        "password": "clave_segura_123"
    })
    assert resp_reg.status_code == 201

    # 2. Iniciamos sesión con ese usuario nuevo
    headers = obtener_headers_auth("ana@ejemplo.com", "clave_segura_123")

    # 3. Creamos un libro y lo prestamos usando el token
    resp_libro = client.post("/libros", json={"titulo": "1984", "autor": "Orwell", "copias_disponibles": 2})
    assert resp_libro.status_code == 201
    libro_id = resp_libro.json()["id"]

    resp_prestamo = client.post("/prestamos", json={"libro_id": libro_id}, headers=headers)
    assert resp_prestamo.status_code == 201
    assert resp_prestamo.json()["mensaje"] == "Préstamo registrado exitosamente"

def test_prestar_libros_sin_copias_da_error_400():
    headers = obtener_headers_auth()  # Usa el usuario de prueba juan@ejemplo.com

    # Primer préstamo: agota la única copia del libro 1
    primer_intento = client.post("/prestamos", json={"libro_id": 1}, headers=headers)
    assert primer_intento.status_code == 201

    # Segundo préstamo: debe fallar con 400
    respuesta_error = client.post("/prestamos", json={"libro_id": 1}, headers=headers)
    assert respuesta_error.status_code == 400
    assert "detail" in respuesta_error.json()
