import pytest
from fastapi.testclient import TestClient
import database
from main import app

client = TestClient(app)

@pytest.fixture(autouse=True)
def db_temporal(tmp_path, monkeypatch):
    # Creamos una ruta de BD temporal única para cada test
    ruta_test = tmp_path / "test_biblioteca.db"
    # Redirigimos DB_PATH de database.py hacia esa BD temporal
    monkeypatch.setattr(database, "DB_PATH", ruta_test)
    # Creamos las tablas y datos iniciales (usuario 1 y libro 1 con 1 copia)
    database.crear_tablas()

# --- PRUEBA 1 (Ejemplo ya resuelto) ---
def test_listar_libros():
    respuesta = client.get("/libros")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert len(datos) == 1
    assert datos[0]["titulo"] == "Cien años de soledad"

def test_crear_y_prestar_libro_exitoso():
    payload_libro = {"titulo": "1984", "autor": "Orwell", "copias_disponibles": 2}
    respuesta_libro = client.post("/libros", json=payload_libro)

    assert respuesta_libro.status_code == 201
    libro_creado = respuesta_libro.json()
    assert "id" in libro_creado
    assert libro_creado["mensaje"] == "Libro creado exitosamente"

    payload_prestamo = {"usuario_id": 1, "libro_id": libro_creado["id"]}
    respuesta_prestamo = client.post("/prestamos", json=payload_prestamo)

    assert respuesta_prestamo.status_code == 201
    assert respuesta_prestamo.json()["mensaje"] == "Préstamo registrado exitosamente"


def test_prestar_libros_sin_copias_da_error_400():
    # El libro 1 empieza con 1 copia disponible
    payload_prestamo = {"usuario_id": 1, "libro_id": 1}

    # Primer préstamo: agota la copia disponible
    primer_intento = client.post("/prestamos", json=payload_prestamo)
    assert primer_intento.status_code == 201

    # Segundo préstamo: debe fallar con 400 porque ya hay 0 copias
    respuesta_error = client.post("/prestamos", json=payload_prestamo)
    assert respuesta_error.status_code == 400
    assert "detail" in respuesta_error.json()
