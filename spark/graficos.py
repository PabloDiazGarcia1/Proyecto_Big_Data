"""Genera una visualizacion del IPC a partir de ipc_variacion con Spark."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from pyspark.sql import functions as F
from lectura_bd import crear_spark, leer_tabla


def generar_grafico(grupo="Índice general", provincia="Valencia"):
    spark = crear_spark()
    try:
        # Filtrar y ordenar en Spark antes de llevar la serie a Pandas.
        df = (
            leer_tabla(spark, "ipc_variacion")
            .filter((F.col("grupo") == grupo) & (F.col("provincia") == provincia))
            .select("fecha", "var_interanual", "var_mensual")
            .orderBy("fecha")
        )
        datos = df.toPandas()
        if datos.empty:
            raise SystemExit(f"No hay datos del IPC para {grupo} / {provincia}.")

        datos["fecha"] = pd.to_datetime(datos["fecha"])
        for nombre in ("var_interanual", "var_mensual"):
            datos[nombre] = pd.to_numeric(datos[nombre], errors="coerce")

        if datos["var_interanual"].notna().any():
            columna = "var_interanual"
            titulo = "Variación interanual del IPC"
            nota = "Comparación con el mismo mes del año anterior."
        else:
            columna = "var_mensual"
            titulo = "Variación mensual del IPC"
            nota = "Sin histórico suficiente para calcular la variación interanual."
            print(nota)

        if not datos[columna].notna().any():
            raise SystemExit("No hay variaciones disponibles para generar el gráfico.")

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(datos["fecha"], datos[columna], marker="o",
                color="#2563a6", linewidth=2)
        ax.set_title(f"{titulo} — {provincia}\n{grupo}")
        ax.set_xlabel("Fecha")
        ax.set_ylabel("Variación (%)")
        ax.axhline(0, color="gray", linestyle="--", linewidth=1)
        ax.grid(axis="y", alpha=0.25)
        fig.autofmt_xdate()
        fig.text(0.5, 0.02, f"Fuente: INE · BolsilloUni / PySpark. {nota}",
                 ha="center", fontsize=9)
        fig.tight_layout(rect=(0, 0.06, 1, 1))

        ruta = Path(__file__).resolve().parents[1] / "docs" / "img" / "ipc_evolucion.png"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(ruta, dpi=150)
        plt.close(fig)
        print(f"Gráfico guardado en: {ruta}")
    finally:
        spark.stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generar la evolución del IPC con Spark")
    parser.add_argument("--grupo", default="Índice general")
    parser.add_argument("--provincia", default="Valencia")
    args = parser.parse_args()
    generar_grafico(args.grupo, args.provincia)
