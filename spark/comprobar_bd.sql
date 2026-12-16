-- Verificacion de la capa cruda, limpia y de los indicadores.
SELECT 'raw_ipc' AS tabla, COUNT(*) AS filas FROM raw_ipc
UNION ALL SELECT 'raw_precio_luz', COUNT(*) FROM raw_precio_luz
UNION ALL SELECT 'ipc', COUNT(*) FROM ipc
UNION ALL SELECT 'precio_luz', COUNT(*) FROM precio_luz
UNION ALL SELECT 'ipc_variacion', COUNT(*) FROM ipc_variacion;

-- El resultado esperado es cero duplicados en las tres tablas limpias.
SELECT 'ipc' AS tabla, COUNT(*) AS claves_duplicadas FROM (
    SELECT fecha, grupo, provincia
    FROM ipc GROUP BY fecha, grupo, provincia HAVING COUNT(*) > 1
) AS duplicados
UNION ALL
SELECT 'precio_luz', COUNT(*) FROM (
    SELECT fecha_hora FROM precio_luz GROUP BY fecha_hora HAVING COUNT(*) > 1
) AS duplicados
UNION ALL
SELECT 'ipc_variacion', COUNT(*) FROM (
    SELECT fecha, grupo, provincia
    FROM ipc_variacion GROUP BY fecha, grupo, provincia HAVING COUNT(*) > 1
) AS duplicados;

-- Cobertura de los indicadores; el NULL refleja la ausencia del mes de referencia.
SELECT MIN(fecha) AS inicio, MAX(fecha) AS fin,
       COUNT(var_mensual) AS mensuales,
       COUNT(var_interanual) AS interanuales,
       COUNT(media_movil_3m) AS medias_moviles
FROM ipc_variacion;

-- Cada indicador debe corresponder a una fila de IPC.
SELECT COUNT(*) AS variaciones_sin_ipc
FROM ipc_variacion v LEFT JOIN ipc i USING (fecha, grupo, provincia)
WHERE i.fecha IS NULL;
