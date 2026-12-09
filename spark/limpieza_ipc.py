from pyspark.sql import functions as F


def limpiar_ipc(df):
    """
    Limpieza de los datos del IPC del INE.
    Proyecto BolsilloUni.
    Autor: Javier Garrido López.

    Columnas de entrada esperadas:
    fecha, grupo, provincia y valor.

    Los datos de entrada deben corresponder a indices
    mensuales del IPC con una misma base de referencia.
    """

    # 1. Normalizar el formato de las fechas
    df = df.withColumn(
        "fecha",
        F.trunc(F.expr("try_cast(fecha as date)"), "month")
    )

    # 2. Eliminar espacios innecesarios
    df = df.withColumn("grupo", F.trim(F.col("grupo")))
    df = df.withColumn("provincia", F.trim(F.col("provincia")))

    # 3. Normalizar los valores numericos
    df = df.withColumn(
        "valor",
        F.regexp_replace(
            F.trim(F.col("valor").cast("string")),
            ",",
            "."
        )
    )

    df = df.withColumn(
        "valor",
        F.expr("try_cast(valor as decimal(18,6))")
    )

    # 4. Eliminar valores nulos
    df = df.dropna(
        subset=["fecha", "grupo", "provincia", "valor"]
    )

    # 5. Eliminar registros vacios o incorrectos
    df = df.filter(
        (F.col("grupo") != "") &
        (F.col("provincia") != "") &
        (F.col("valor") > 0)
    )

    # 6. Normalizar el nombre de Valencia
    df = df.withColumn(
        "provincia",
        F.when(
            F.lower(F.col("provincia")).isin(
                "valencia",
                "valència",
                "valencia/valència"
            ),
            "Valencia"
        ).otherwise(F.col("provincia"))
    )

    # 7. Seleccionar las columnas finales
    df = df.select("fecha", "grupo", "provincia", "valor")

    # 8. Eliminar duplicados exactos
    df = df.dropDuplicates()

    # 9. Detectar registros contradictorios
    claves = ["fecha", "grupo", "provincia"]

    conflictos = (
        df.groupBy(*claves)
        .count()
        .filter(F.col("count") > 1)
        .select(*claves)
    )

    # Excluir registros contradictorios
    df = df.join(conflictos, on=claves, how="left_anti")

    # 10. Ordenar los datos limpios
    df = df.orderBy("provincia", "grupo", "fecha")

    return df
