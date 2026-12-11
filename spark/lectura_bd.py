import os
from pathlib import Path
from pyspark.sql import SparkSession


# Cargar las variables de configuración del archivo .env
ruta_env = Path(__file__).resolve().parents[1] / ".env"

if ruta_env.exists():
    with open(ruta_env, encoding="utf-8-sig") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                os.environ.setdefault(
                    clave.strip(), valor.strip().strip("\"'")
                )


# Configuración de PostgreSQL
DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.environ["POSTGRES_DB"]
DB_USER = os.environ["POSTGRES_USER"]
DB_PASSWORD = os.environ["POSTGRES_PASSWORD"]

JDBC_URL = f"jdbc:postgresql://{DB_HOST}:{DB_PORT}/{DB_NAME}"


# Crear sesión de Spark
def crear_spark():
    return (
        SparkSession.builder
        .appName("BolsilloUni-LecturaBD")
        .master("local[2]")
        .config(
            "spark.jars.packages",
            "org.postgresql:postgresql:42.7.4"
        )
        .getOrCreate()
    )


# Leer una tabla de PostgreSQL
def leer_tabla(spark, tabla):
    return (
        spark.read.format("jdbc")
        .option("url", JDBC_URL)
        .option("dbtable", tabla)
        .option("user", DB_USER)
        .option("password", DB_PASSWORD)
        .option("driver", "org.postgresql.Driver")
        .load()
    )


# Programa principal
if __name__ == "__main__":
    spark = crear_spark()

    try:
        for tabla in ["raw_ipc", "raw_precio_luz"]:
            df = leer_tabla(spark, tabla)

            print(f"\nTabla: {tabla}")
            df.printSchema()
            df.show(5, truncate=80)
            print(f"Total de registros: {df.count()}")

    finally:
        spark.stop()