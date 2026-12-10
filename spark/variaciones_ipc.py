import psycopg2
from psycopg2.extras import execute_values
from pyspark.sql import functions as F
from pyspark.sql.window import Window

from lectura_bd import (
    crear_spark,
    leer_tabla,
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)


def calcular_variaciones(df):

    df = df.withColumn(
        "mes",
        F.year("fecha") * 12 + F.month("fecha")
    )

    ventana = Window.partitionBy(
        "grupo", "provincia"
    ).orderBy("mes")

    mensual = ventana.rangeBetween(-1, -1)
    anual = ventana.rangeBetween(-12, -12)
    movil = ventana.rangeBetween(-2, 0)

    df = df.withColumn(
        "valor_anterior",
        F.max("valor").over(mensual)
    )

    df = df.withColumn(
        "valor_anual",
        F.max("valor").over(anual)
    )

    df = df.withColumn(
        "var_mensual",
        F.round(
            (F.try_divide("valor", "valor_anterior") - 1) * 100,
            4
        )
    )

    df = df.withColumn(
        "var_interanual",
        F.round(
            (F.try_divide("valor", "valor_anual") - 1) * 100,
            4
        )
    )

    df = df.withColumn(
        "media_movil_3m",
        F.when(
            F.count("valor").over(movil) == 3,
            F.round(F.avg("valor").over(movil), 4)
        )
    )

    return df.select(
        "fecha",
        "grupo",
        "provincia",
        "var_mensual",
        "var_interanual",
        "media_movil_3m"
    )


def guardar_variaciones(df):

    registros = [
        tuple(fila)
        for fila in df.toLocalIterator()
    ]

    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

    try:
        with conn:
            with conn.cursor() as cur:

                if registros:
                    execute_values(
                        cur,
                        """
                        INSERT INTO ipc_variacion
                        (
                            fecha,
                            grupo,
                            provincia,
                            var_mensual,
                            var_interanual,
                            media_movil_3m
                        )
                        VALUES %s
                        ON CONFLICT (fecha, grupo, provincia)
                        DO UPDATE SET
                            var_mensual = EXCLUDED.var_mensual,
                            var_interanual = EXCLUDED.var_interanual,
                            media_movil_3m = EXCLUDED.media_movil_3m
                        """,
                        registros
                    )

        print("Variaciones guardadas correctamente")
        print("Total registros guardados:", len(registros))

    finally:
        conn.close()


if __name__ == "__main__":

    spark = crear_spark()

    try:
        ipc = leer_tabla(spark, "ipc")

        variaciones = calcular_variaciones(ipc)

        print("\nVARIACIONES DEL IPC")

        variaciones.orderBy(
            "provincia", "grupo", "fecha"
        ).show(20, truncate=False)

        print("Total registros:", variaciones.count())

        guardar_variaciones(variaciones)

    finally:
        spark.stop()