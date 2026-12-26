import sqlite3
from datetime import datetime
from pathlib import Path
from seguridad import encriptar_password

DB_PATH = Path(__file__).parent / "biblioteca.db"

# Reutilizamos las excepciones que ya creaste
class LibroNoDisponibleError(Exception):
    pass

class LimitePrestamosError(Exception):
    pass

def crear_tablas() -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")  # <--- CAMBIO: Activa llaves foráneas
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL
    )
""")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS libros (
            id INTEGER PRIMARY KEY,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            copias_disponibles INTEGER NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prestamos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            libro_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
            FOREIGN KEY (libro_id) REFERENCES libros(id)
        )
    """)

    # <--- CAMBIO: Agregamos email y password_hash para que no falle el NOT NULL
    cursor.execute(
        "INSERT OR IGNORE INTO usuarios (id, nombre, email, password_hash) VALUES (?, ?, ?, ?)",
        (1, "Juan", "juan@ejemplo.com", encriptar_password("123456"))
    )
    cursor.execute(
        "INSERT OR IGNORE INTO libros (id, titulo, autor, copias_disponibles) VALUES (1, 'Cien años de soledad', 'Gabriel García Márquez', 1)"
    )

    conn.commit()
    conn.close()

def prestar_libro_db(usuario_id: int, libro_id: int) -> None:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")  # <--- CAMBIO: Activa llaves foráneas
    cursor = conn.cursor()

    try:
        # 1. Verificar usuario
        cursor.execute("SELECT 1 FROM usuarios WHERE id = ?", (usuario_id,))
        if cursor.fetchone() is None:
            raise ValueError("Usuario no encontrado")

        # 2. Verificar libro y copias disponibles
        cursor.execute("SELECT copias_disponibles FROM libros WHERE id = ?", (libro_id,))
        fila = cursor.fetchone()
        if fila is None:
            raise ValueError("Libro no encontrado")

        copias_disponibles = fila[0]
        if copias_disponibles <= 0:
            raise LibroNoDisponibleError("No hay copias disponibles")

        # 3. Contar préstamos activos del usuario
        cursor.execute("SELECT COUNT(*) FROM prestamos WHERE usuario_id = ?", (usuario_id,))
        total_prestamos = cursor.fetchone()[0]
        if total_prestamos >= 3:
            raise LimitePrestamosError("Límite de 3 libros alcanzado")

        # 4. Registrar el préstamo
        fecha_actual = datetime.now().isoformat()
        cursor.execute(
            "INSERT INTO prestamos (usuario_id, libro_id, fecha) VALUES (?, ?, ?)",
            (usuario_id, libro_id, fecha_actual)
        )

        # 5. Descontar una copia disponible
        cursor.execute(
            "UPDATE libros SET copias_disponibles = copias_disponibles - 1 WHERE id = ?",
            (libro_id,)
        )

        conn.commit()
        print("Préstamo guardado en base de datos.")
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def crear_libro_db(titulo: str, autor: str, copias_disponibles: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO libros (titulo, autor, copias_disponibles) VALUES (?, ?, ?)",
            (titulo, autor, copias_disponibles)
        )
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def registrar_usuario_db(nombre: str, email: str, password_hash: str) -> int:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (nombre, email, password_hash) VALUES (?, ?, ?)",
            (nombre, email, password_hash)
        )
        nuevo_id = cursor.lastrowid
        conn.commit()
        return nuevo_id
    except sqlite3.IntegrityError:
        conn.rollback()
        raise ValueError("El correo ya está registrado")
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# <--- CAMBIO: Nombre corregido a 'por_email' y añadido try...finally para cerrar conn
def obtener_usuario_por_email(email: str) -> tuple | None:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "SELECT id, nombre, email, password_hash FROM usuarios WHERE email = ?",
            (email,)
        )
        return cursor.fetchone()
    finally:
        conn.close()


if __name__ == "__main__":
    crear_tablas()
    prestar_libro_db(usuario_id=1, libro_id=1)
