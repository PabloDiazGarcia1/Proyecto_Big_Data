# BolsilloUni

Producto de datos para estudiantes universitarios de València. Recoge datos de precios (IPC del INE) y de la electricidad (REE), los limpia con Spark, los guarda en PostgreSQL y permite preguntar en lenguaje natural a un asistente que responde solo con datos reales.

Equipo 2 · Proyecto Big Data I · Grado en Ciencia de Datos · Universidad Europea de Valencia

## Requisitos

- Docker Desktop (con Docker Compose)
- Git

## Arranque

1. Clona el repositorio y entra en la carpeta.
2. Copia las variables de entorno y rellénalas:

   ```bash
   cp .env.example .env
   ```

   En PowerShell: `Copy-Item .env.example .env`

   Rellena `LLM_API_KEY` con tu clave de Gemini para que funcione el chat.

3. Levanta los servicios:

   ```bash
   docker compose up
   ```

4. Comprueba que la base de datos tiene las tablas:

   ```bash
   docker compose exec postgres psql -U bolsillouni -c "\dt"
   ```

   Deben aparecer `raw_ipc`, `raw_precio_luz`, `ipc`, `ipc_variacion` y `precio_luz`.

Para repetir el arranque desde cero (borra los datos): `docker compose down -v`

## Estructura

| Carpeta | Contenido |
|---|---|
| `ingesta/` | Scripts que consultan INE y REE y guardan los datos crudos |
| `sql/` | Esquema de la base de datos |
| `spark/` | Limpieza, variaciones y agregados con Spark |
| `api/` | API con FastAPI y módulo del LLM |
| `front/` | Interfaz web |
| `docs/` | Contrato de endpoints, documento técnico y notas |
| `informes/` | Informes de cada sesión |

## Cómo trabajamos

- La rama base es `develop`. `main` queda para las versiones estables y la entrega final.
- Cada tarea va en su rama, sale de `develop` y entra con una pull request revisada por otro compañero.
- Las claves nunca se suben: van en `.env`, que Git ignora.

## Estado

En desarrollo.