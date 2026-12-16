FROM python:3.11-slim-bookworm

# Instalar Java, necesario para Spark
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    openjdk-17-jre-headless && \
    rm -rf /var/lib/apt/lists/*

# Configurar Python
ENV PYTHONUNBUFFERED=1
ENV PYSPARK_PYTHON=python

# Directorio de trabajo
WORKDIR /app

# Instalar dependencias
RUN pip install --no-cache-dir \
    pyspark==4.0.1 \
    psycopg2-binary==2.9.10

# Reutilizar la capa de Spark al cambiar dependencias de visualizacion
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar los archivos de Spark
COPY . /app/spark/

# Ejecutar el procesamiento cada hora y reintentar si falla
CMD ["sh", "-c", "while true; do if python spark/transformacion_datos.py && python spark/variaciones_ipc.py; then echo 'Procesamiento completado. Esperando 3600 segundos...'; sleep 3600; else echo 'Error en el procesamiento. Reintentando en 60 segundos...'; sleep 60; fi; done"]
