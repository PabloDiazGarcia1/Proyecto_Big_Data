from datetime import timezone
import psycopg2
from psycopg2.extras import execute_values

from lectura_bd import (
    DB_HOST,
    DB_PORT,
    DB_NAME,
    DB_USER,
    DB_PASSWORD
)


def guardar_datos(ipc, luz):

    registros_ipc = [
        (fila.fecha, fila.grupo, fila.provincia, fila.valor)
        for fila in ipc.toLocalIterator()
    ]

    registros_luz = [
        (fila.fecha_hora.astimezone(timezone.utc), fila.precio_mwh)
        for fila in luz.toLocalIterator()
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

                cur.execute("SET TIME ZONE 'Europe/Madrid'")

                if registros_ipc:
                    execute_values(
                        cur,
                        """
                        INSERT INTO ipc
                            (fecha, grupo, provincia, valor)
                        VALUES %s
                        ON CONFLICT (fecha, grupo, provincia)
                        DO UPDATE SET valor = EXCLUDED.valor
                        """,
                        registros_ipc
                    )

                if registros_luz:
                    execute_values(
                        cur,
                        """
                        INSERT INTO precio_luz
                            (fecha_hora, precio_mwh)
                        VALUES %s
                        ON CONFLICT (fecha_hora)
                        DO UPDATE SET
                            precio_mwh = EXCLUDED.precio_mwh
                        """,
                        registros_luz
                    )

        print("Registros IPC procesados:", len(registros_ipc))
        print("Registros electricidad procesados:", len(registros_luz))
        print("Datos guardados correctamente en PostgreSQL")

    finally:
        conn.close()