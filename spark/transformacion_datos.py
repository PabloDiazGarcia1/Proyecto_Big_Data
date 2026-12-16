import sys
from pyspark.sql import functions as F
from lectura_bd import crear_spark, leer_tabla
from limpieza_ipc import limpiar_ipc
from guardado_bd import guardar_datos


def transformar_ipc(df):

    esquema = """
        ARRAY<STRUCT<
            Nombre: STRING,
            COD: STRING,
            Data: ARRAY<STRUCT<
                Anyo: INT,
                FK_Periodo: INT,
                Fecha: BIGINT,
                Valor: DOUBLE,
                Secreto: BOOLEAN
            >>
        >>
    """

    df = df.select(
        F.explode(
            F.from_json("payload", esquema)
        ).alias("serie")
    )

    # Seleccionar únicamente índices del IPC
    df = df.filter(
        F.trim(F.col("serie.Nombre")).endswith(". Índice.")
    )

    df = df.select(
        F.col("serie.Nombre").alias("nombre"),
        F.explode("serie.Data").alias("dato")
    )

    df = df.filter(
        (F.col("dato.Secreto") == False) &
        F.col("dato.FK_Periodo").between(1, 12)
    )

    df = df.select(
        F.make_date(
            F.col("dato.Anyo"),
            F.col("dato.FK_Periodo"),
            F.lit(1)
        ).alias("fecha"),

        F.trim(
    F.split(F.col("nombre"), r"\.")[1]
).alias("grupo"),

        F.trim(
            F.substring_index("nombre", ".", 1)
        ).alias("provincia"),

        F.col("dato.Valor").alias("valor")
    )

    return df.dropna().dropDuplicates()


def transformar_luz(df):

    esquema = """
        STRUCT<
            included: ARRAY<STRUCT<
                type: STRING,
                attributes: STRUCT<
                    values: ARRAY<STRUCT<
                        value: DOUBLE,
                        datetime: STRING
                    >>
                >
            >>
        >
    """

    df = df.select(
        F.explode(
            F.from_json("payload", esquema)["included"]
        ).alias("serie")
    )

    # Seleccionar el precio PVPC
    df = df.filter(F.col("serie.type") == "PVPC")

    df = df.select(
        F.explode("serie.attributes.values").alias("dato")
    )

    df = df.select(
        F.to_timestamp(
            "dato.datetime"
        ).alias("fecha_hora"),

        F.col("dato.value").alias("precio_mwh")
    )

    return df.dropna().dropDuplicates()

if __name__ == "__main__":

    spark = crear_spark()
    spark.conf.set("spark.sql.session.timeZone", "Europe/Madrid")

    try:
        raw_ipc = leer_tabla(spark, "raw_ipc")
        raw_luz = leer_tabla(spark, "raw_precio_luz")

        # Comprobar que la ingesta ha guardado datos
        if raw_ipc.count() == 0 or raw_luz.count() == 0:
            print("Las tablas crudas están vacías: se reintentará más tarde.")
            sys.exit(1)

        ipc = transformar_ipc(raw_ipc)
        luz = transformar_luz(raw_luz)

        print("Registros IPC antes de la limpieza:", ipc.count())

        ipc = limpiar_ipc(ipc)

        print("Registros IPC después de la limpieza:", ipc.count())

        # Una respuesta JSON sin observaciones tampoco es una ingesta válida.
        if ipc.isEmpty() or luz.isEmpty():
            print("No hay observaciones válidas del IPC o de REE: se reintentará más tarde.")
            sys.exit(1)

        print("\nDATOS TRANSFORMADOS DEL IPC")
        ipc.printSchema()
        ipc.show(20, truncate=False)
        print("Total registros IPC:", ipc.count())

        print("\nDATOS TRANSFORMADOS DE ELECTRICIDAD")
        luz.printSchema()
        luz.show(20, truncate=False)
        print("Total registros electricidad:", luz.count())

        print("\nGUARDANDO DATOS EN POSTGRESQL")

        guardar_datos(ipc, luz)

    finally:
        spark.stop()