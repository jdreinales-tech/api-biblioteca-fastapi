# API REST - Gestion de biblioteca

API desarrollada en Python con FastAPI, PostgreSQL y SQLAlchemy para administrar el catálogo de libros, préstamos y devoluciones. Incluye autenticación de usuarios mediante JWT, validación de reglas de negocio, despliegue en contenedores y pruebas automatizadas.

Tecnologías

• Backend: Python 3, FastAPI & Pydantic
• Base de datos & ORM: PostgreSQL, SQLAlchemy
• Seguridad: Autenticación con JWT (JSON Web Tokens)
• Infraestructura: Docker & Docker Compose
• Testing: Pytest

Cómo ejecutar el proyecto

Opción 1: Con Docker (Recomendado)

1. Configurar las variables de entorno (crear un archivo .env basado en .env.example con las credenciales de PostgreSQL y la clave secreta de JWT).
2. Construir y levantar los contenedores de la API y la base de datos:bash
   docker compose up --build -d
   Usa el código con precaución.
3. Acceder a la documentación interactiva en http: //localhost:8000/docs.

Opción 2: Ejecución local

1. Crear y activar el entorno virtual:bash
   python -m venv venv
   source venv/bin/activate # En Windows: venv\Scripts\activate
   Usa el código con precaución.
2. Instalar dependencias:bash
   pip install -r requirements.txt
   Usa el código con precaución.
3. Asegurarse de tener una instancia de PostgreSQL activa y configurada en las variables de entorno.
4. Iniciar el servidor:bash
   fastapi dev main.py
   Usa el código con precaución.

Autenticación y Pruebas

• Autenticación: Para acceder a los endpoints protegidos, registra un usuario, obtén tu token en el endpoint de login (/login o /token) y envíalo en la cabecera Authorization: Bearer <tu_token>.
• Ejecutar pruebas automatizadas:bash
pytest
Usa el código con precaución.

