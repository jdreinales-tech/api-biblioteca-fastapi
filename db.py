import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Carga las variables del archivo .env si existe
load_dotenv()

# Si no hay DATABASE_URL en el .env, usa SQLite por defecto
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./biblioteca.db")

# En SQLite hace falta check_same_thread=False para FastAPI; en PostgreSQL no se usa
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

def get_db():
    """Dependencia de FastAPI: abre una sesión por petición y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
