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

# Copiar los archivos de Spark
COPY . /app/spark/

# Ejecutar el procesamiento
CMD ["sh", "-c", "python spark/transformacion_datos.py && python spark/variaciones_ipc.py"]