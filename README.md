# API REST - Gestión de Biblioteca

API backend profesional desarrollada en Python con **FastAPI**, **SQLAlchemy 2.0** y **PostgreSQL**, contenerizada con **Docker** y asegurada con **Argon2 + JWT**.

## Stack Tecnológico

- **Backend:** Python 3.12, FastAPI, Pydantic
- **Base de Datos & ORM:** PostgreSQL 16, SQLAlchemy 2.0
- **Seguridad:** PyJWT, pwdlib (Argon2), OAuth2
- **Testing & DevOps:** Pytest, Docker, Docker Compose

## Levantar el proyecto con Docker (Recomendado)

1. Clonar el repositorio y entrar a la carpeta:
   `git clone https://github.com`
2. Construir y levantar los contenedores (API + PostgreSQL):
   `docker compose up --build -d`
3. Abrir la documentación interactiva en el navegador:
   `http://localhost:8000/docs`

## Ejecutar pruebas automatizadas

`pytest`
