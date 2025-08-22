# Dockerfile para todos los microservicios
# Este Dockerfile es un template, úsalo en cada carpeta.

# Utiliza una imagen base de Python ligera
FROM python:3.9-slim

# Establece el directorio de trabajo
WORKDIR /app

# Copia los archivos de dependencias
COPY requirements.txt .

# Instala las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de la aplicación
COPY . .

# Expone el puerto por defecto de Flask
EXPOSE 5000

# Comando para correr la aplicación
CMD ["python", "app.py"]