# Usamos una imagen oficial ligera de Python 3.12
FROM python:3.12-slim

# Evita que Python genere archivos .pyc y asegura que los logs salgan en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# Copiamos primero requirements.txt para aprovechar la caché de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código de la aplicación
COPY . .

# Exponemos el puerto donde correrá FastAPI
EXPOSE 8000

# Reemplaza la última línea CMD de tu Dockerfile por esta:
CMD ["sh", "-c", "fastapi run main.py --port ${PORT:-8000} --host 0.0.0.0"]
