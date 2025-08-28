
# Pipeline de Dados com IoT e Docker

Projeto completo para processar leituras de temperatura de dispositivos IoT,
armazenar no PostgreSQL via Docker e visualizar em um dashboard com Streamlit + Plotly.

## 1) Pré-requisitos
- Git instalado
- Python 3.10+
- Docker e Docker Compose
- Conta no Kaggle e download do dataset **Temperature Readings: IoT Devices** (CSV)

## 2) Passos Rápidos
```bash
# Clone o repositório (ou extraia o zip deste projeto)
cd iot-iot-docker-pipeline

# Crie e ajuste variáveis
cp .env.example .env  # edite a senha se quiser e o caminho do CSV

# Suba o Postgres
docker compose up -d

# Instale dependências do Python (recomendado usar venv)
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Coloque o CSV dentro de ./data (ajuste nome no .env se necessário)
# Ingestão de dados
python -m src.ingest

# Rode o dashboard
streamlit run dashboard.py
```

> **Dica**: se a pasta `sql/` estiver montada na primeira subida do container, o Postgres
já cria a tabela e as views automaticamente. O `ingest.py` também garante o schema se precisar.

## 3) Estrutura
```
.
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── README.md
├── dashboard.py
├── src/
│   ├── db.py
│   └── ingest.py
├── sql/
│   ├── 01_schema.sql
│   └── 02_views.sql
├── data/
│   └── temperature_readings.csv  # (adicione aqui)
└── .gitignore
```

## 4) Banco de Dados
Tabela principal `temperature_readings`:
- `device_id` (TEXT)
- `reading_time` (TIMESTAMPTZ)
- `temperature` (DOUBLE PRECISION)
- `raw` (JSONB) – metadados opcionais preservados do CSV

### Views SQL
1. **avg_temp_por_dispositivo**: média de temperatura por device.
2. **leituras_por_hora**: contagem de leituras por hora do dia (America/Sao_Paulo).
3. **temp_max_min_por_dia**: temperaturas máxima e mínima por data (America/Sao_Paulo).

## 5) Streamlit
O `dashboard.py` carrega as 3 views e exibe:
- Gráfico de barras da média por device
- Linha com contagem por hora
- Linha com máximas e mínimas por dia

## 6) Git & GitHub
```bash
git init
git add .
git commit -m "Projeto inicial: Pipeline de Dados IoT"
git branch -M main
git remote add origin URL_DO_SEU_REPOSITORIO
git push -u origin main
```

## 7) Ajustes no CSV
O `src/ingest.py` tenta detectar automaticamente as colunas:
- **device_id**: uma de [device, device_id, id, sensor, node]
- **reading_time**: uma de [ts, timestamp, datetime, date, time]
- **temperature**: uma de [temperature, temp, value, reading, degrees, celsius]

Se seu CSV tiver nomes diferentes, renomeie os cabeçalhos ou ajuste a lista no código.

## 8) Troubleshooting
- **Conexão recusada**: confirme `docker compose ps` e a porta `5432` livre.
- **Views vazias**: verifique se o CSV foi ingerido e as datas/horas fazem sentido.
- **Timezone**: altere `America/Sao_Paulo` em `sql/02_views.sql` se necessário.

---

Bons estudos e boas análises! ✨
