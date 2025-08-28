"""
Carrega um CSV com leituras de temperatura e insere no PostgreSQL.
Suporta mapeamento flexível de colunas comuns do dataset do Kaggle.

Uso:
1) Crie e preencha o arquivo .env (copie de .env.example)
2) Ative o Postgres com Docker: `docker compose up -d`
3) Coloque o CSV em `data/temperature_readings.csv` (ou ajuste CSV_PATH no .env)
4) Rode: `python -m src.ingest`
"""

import os
import pandas as pd
from sqlalchemy import text, types
from dotenv import load_dotenv
from .db import get_engine

load_dotenv()

CSV_PATH = os.getenv("CSV_PATH", "./data/temperature_readings.csv")

# Tentativa de detectar colunas do CSV com nomes comuns
CAND_DEVICE = ["device", "device_id", "id", "sensor", "node"]
CAND_TS = ["ts", "timestamp", "datetime", "date", "time"]
CAND_TEMP = ["temperature", "temp", "value", "reading", "degrees", "celsius"]


def _norm(s: str) -> str:
    return s.lower().replace(" ", "").replace("-", "_")


def _find(col_candidates, df_cols):
    norm_map = {_norm(c): c for c in df_cols}
    for cand in col_candidates:
        key = _norm(cand)
        for k, original in norm_map.items():
            if key == k or key in k or k in key:
                return original
    return None


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    # Detecta colunas prováveis
    device_col = _find(CAND_DEVICE, df.columns)
    ts_col = _find(CAND_TS, df.columns)
    temp_col = _find(CAND_TEMP, df.columns)

    missing = [name for name, col in [("device_id", device_col), ("reading_time", ts_col), ("temperature", temp_col)] if col is None]
    if missing:
        raise ValueError(
            f"Não consegui detectar as colunas obrigatórias no CSV: {missing}. "
            f"Colunas do CSV: {list(df.columns)}"
        )

    # Renomeia para o padrão do banco
    df = df.rename(columns={device_col: "device_id", ts_col: "reading_time", temp_col: "temperature"})

    # Tipos
    df["reading_time"] = pd.to_datetime(df["reading_time"], errors="coerce", utc=True)
    df["temperature"] = pd.to_numeric(df["temperature"], errors="coerce")
    df["device_id"] = df["device_id"].astype(str)

    # Limpeza
    df = df.dropna(subset=["device_id", "reading_time", "temperature"])
    df = df.drop_duplicates(subset=["device_id", "reading_time"])

    # Preserva outras colunas no RAW (opcional)
    extra_cols = [c for c in df.columns if c not in {"device_id", "reading_time", "temperature"}]
    if extra_cols:
        df["raw"] = df[extra_cols].to_dict(orient="records")
    else:
        df["raw"] = None

    # Mantém apenas as colunas finais
    df = df[["device_id", "reading_time", "temperature", "raw"]]
    return df


def ensure_schema(engine):
    # Garante a tabela e índices (caso o container tenha iniciado sem os scripts SQL)
    schema_sql = """
    CREATE TABLE IF NOT EXISTS temperature_readings (
        id BIGSERIAL PRIMARY KEY,
        device_id TEXT NOT NULL,
        reading_time TIMESTAMPTZ NOT NULL,
        temperature DOUBLE PRECISION NOT NULL,
        raw JSONB
    );
    CREATE INDEX IF NOT EXISTS idx_tr_device_time ON temperature_readings (device_id, reading_time);
    CREATE INDEX IF NOT EXISTS idx_tr_time ON temperature_readings (reading_time);
    """
    with engine.begin() as conn:
        conn.execute(text(schema_sql))


def save_dataframe(df: pd.DataFrame, engine):
    dtype = {
        "device_id": types.Text(),
        "reading_time": types.DateTime(timezone=True),
        "temperature": types.Float(precision=53),
        "raw": types.JSON(),
    }
    df.to_sql(
        "temperature_readings",
        engine,
        if_exists="append",
        index=False,
        dtype=dtype,
        method="multi",
        chunksize=5000,
    )


def main():
    print(f"Lendo CSV: {CSV_PATH}")
    df = pd.read_csv(CSV_PATH, engine="python")
    df = prepare_dataframe(df)

    engine = get_engine()
    ensure_schema(engine)
    save_dataframe(df, engine)

    with engine.begin() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM temperature_readings")).scalar_one()
    print(f"Inserção concluída. Linhas totais na tabela: {total}")


if __name__ == "__main__":
    main()
