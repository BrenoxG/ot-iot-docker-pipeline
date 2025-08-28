
-- Criação da tabela principal de leituras
CREATE TABLE IF NOT EXISTS temperature_readings (
    id BIGSERIAL PRIMARY KEY,
    device_id TEXT NOT NULL,
    reading_time TIMESTAMPTZ NOT NULL,
    temperature DOUBLE PRECISION NOT NULL,
    raw JSONB
);

-- Índices úteis
CREATE INDEX IF NOT EXISTS idx_tr_device_time ON temperature_readings (device_id, reading_time);
CREATE INDEX IF NOT EXISTS idx_tr_time ON temperature_readings (reading_time);
