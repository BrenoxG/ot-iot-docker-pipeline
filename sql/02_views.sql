
-- 1) Média de temperatura por dispositivo
CREATE OR REPLACE VIEW avg_temp_por_dispositivo AS
SELECT
    device_id,
    ROUND(AVG(temperature)::numeric, 2) AS avg_temp
FROM temperature_readings
GROUP BY device_id
ORDER BY device_id;

-- 2) Contagem de leituras por hora (ajustado para America/Sao_Paulo)
CREATE OR REPLACE VIEW leituras_por_hora AS
SELECT
    EXTRACT(HOUR FROM (reading_time AT TIME ZONE 'America/Sao_Paulo'))::int AS hora,
    COUNT(*) AS contagem
FROM temperature_readings
GROUP BY 1
ORDER BY 1;

-- 3) Temperaturas máxima e mínima por dia (ajustado para America/Sao_Paulo)
CREATE OR REPLACE VIEW temp_max_min_por_dia AS
SELECT
    DATE((reading_time AT TIME ZONE 'America/Sao_Paulo')) AS data,
    MAX(temperature) AS temp_max,
    MIN(temperature) AS temp_min
FROM temperature_readings
GROUP BY 1
ORDER BY 1;
