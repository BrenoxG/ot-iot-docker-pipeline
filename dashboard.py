
import os
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
from src.db import get_engine
from sqlalchemy import text


load_dotenv()
engine = get_engine()

st.set_page_config(page_title="Dashboard de Temperaturas IoT", layout="wide")
st.title("Dashboard de Temperaturas IoT")

@st.cache_data(ttl=60)
def load_view(view_name: str) -> pd.DataFrame:
    return pd.read_sql(f"SELECT * FROM {view_name}", engine)

# KPIs rápidos
col1, col2, col3 = st.columns(3)
with engine.begin() as conn:
    total = conn.execute(text("SELECT COUNT(*) FROM temperature_readings")).scalar()
    devices = conn.execute(text("SELECT COUNT(DISTINCT device_id) FROM temperature_readings")).scalar()
    last_ts = conn.execute(text("SELECT MAX(reading_time) FROM temperature_readings")).scalar()


col1.metric("Leituras inseridas", f"{total:,}".replace(",", "."))
col2.metric("Dispositivos únicos", f"{devices:,}".replace(",", "."))
col3.metric("Última leitura", str(last_ts))

st.markdown("---")

# Gráfico 1: Média de temperatura por dispositivo
st.header("Média de Temperatura por Dispositivo")
df_avg_temp = load_view("avg_temp_por_dispositivo")
fig1 = px.bar(df_avg_temp, x="device_id", y="avg_temp", labels={"device_id": "Dispositivo", "avg_temp": "Média (°C)"})
st.plotly_chart(fig1, use_container_width=True)

# Gráfico 2: Contagem de leituras por hora
st.header("Leituras por Hora do Dia (America/Sao_Paulo)")
df_leituras_hora = load_view("leituras_por_hora")
fig2 = px.line(df_leituras_hora, x="hora", y="contagem", markers=True,
               labels={"hora": "Hora do Dia", "contagem": "Leituras"})
st.plotly_chart(fig2, use_container_width=True)

# Gráfico 3: Temperaturas máximas e mínimas por dia
st.header("Temperaturas Máximas e Mínimas por Dia (America/Sao_Paulo)")
df_temp_max_min = load_view("temp_max_min_por_dia")
fig3 = px.line(df_temp_max_min, x="data", y=["temp_max", "temp_min"], markers=True,
               labels={"value": "Temperatura (°C)", "variable": "Métrica"})
st.plotly_chart(fig3, use_container_width=True)

st.caption("Views SQL: avg_temp_por_dispositivo, leituras_por_hora, temp_max_min_por_dia")
