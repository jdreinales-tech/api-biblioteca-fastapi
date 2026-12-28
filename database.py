from sqlalchemy import select, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from db import Base, engine, SessionLocal
from models import Usuario, Libro, Prestamo
from seguridad import encriptar_password

class LibroNoDisponibleError(Exception):
    pass

class LimitePrestamosError(Exception):
    pass

def crear_tablas(custom_engine=None) -> None:
    """Crea todas las tablas definidas en models.py si no existen."""
    target_engine = custom_engine or engine
    Base.metadata.create_all(bind=target_engine)

    # Insertamos datos iniciales de prueba si la tabla está vacía
    Session = SessionLocal if custom_engine is None else SessionLocal.__class__(bind=custom_engine)
    db = Session()
    try:
        if db.scalar(select(func.count(Usuario.id))) == 0:
            usuario_inicial = Usuario(
                id=1,
                nombre="Juan",
                email="juan@ejemplo.com",
                password_hash=encriptar_password("123456"),
                rol="admin",
            )
            db.add(usuario_inicial)

        if db.scalar(select(func.count(Libro.id))) == 0:
            libro_inicial = Libro(
                id=1,
                titulo="Cien años de soledad",
                autor="Gabriel García Márquez",
                copias_disponibles=1,
            )
            db.add(libro_inicial)

        db.commit()
    finally:
        db.close()

def listar_libros_db(db: Session, skip: int = 0, limit: int = 10, buscar: str | None = None) -> list[Libro]:
    consulta = select(Libro)
    if buscar:
        # ilike busca sin importar mayúsculas o minúsculas en PostgreSQL
        patron = f"%{buscar}%"
        consulta = consulta.where(
            or_(Libro.titulo.ilike(patron), Libro.autor.ilike(patron))
        )
    consulta = consulta.offset(skip).limit(limit)
    return list(db.scalars(consulta).all())

def crear_libro_db(db: Session, titulo: str, autor: str, copias_disponibles: int) -> int:
    nuevo_libro = Libro(
        titulo=titulo,
        autor=autor,
        copias_disponibles=copias_disponibles,
    )
    try:
        db.add(nuevo_libro)
        db.commit()
        db.refresh(nuevo_libro)
        return nuevo_libro.id
    except IntegrityError:
        db.rollback()
        raise ValueError("Error de integridad al crear el libro")


def registrar_usuario_db(db: Session, nombre: str, email: str, password_hash: str) -> int:
    nuevo_usuario = Usuario(
        nombre=nombre,
        email=email,
        password_hash=password_hash,
    )
    try:
        db.add(nuevo_usuario)
        db.commit()
        db.refresh(nuevo_usuario)
        return nuevo_usuario.id
    except IntegrityError:
        db.rollback()
        raise ValueError("El correo ya está registrado")

def obtener_usuario_por_email(db: Session, email: str) -> Usuario | None:
    return db.scalar(select(Usuario).where(Usuario.email == email))

def prestar_libro_db(db: Session, usuario_id: int, libro_id: int) -> None:
    # 1. Buscar usuario y libro por llave primaria con db.get()
    usuario = db.get(Usuario, usuario_id)
    libro = db.get(Libro, libro_id)

    if usuario is None or libro is None:
        raise ValueError("Usuario o libro no encontrado")

    # 2. Verificar stock disponible
    if libro.copias_disponibles <= 0:
        raise LibroNoDisponibleError("No hay copias disponibles")

    # 3. Contar préstamos actuales del usuario
    total_prestamos = db.scalar(
        select(func.count(Prestamo.id)).where(Prestamo.usuario_id == usuario_id)
    )
    if total_prestamos >= 3:
        raise LimitePrestamosError("Límite de 3 libros alcanzado")

    # 4. Registrar préstamo y descontar copia en la misma transacción
    nuevo_prestamo = Prestamo(usuario_id=usuario_id, libro_id=libro_id)
    libro.copias_disponibles -= 1
    db.add(nuevo_prestamo)
    db.commit()

def obtener_usuario_por_id(db: Session, usuario_id: int) -> Usuario | None:
    return db.get(Usuario, usuario_id)