import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="V3lvet3xpl0it Autopilot", layout="wide")
st.title("📊 V3lvet3xpl0it Autopilot - Dashboard de Leads")

conn = sqlite3.connect("leads.db")
df = pd.read_sql_query("SELECT id, name, email, source, created_at FROM leads ORDER BY created_at DESC", conn)
conn.close()

if df.empty:
    st.warning("Aún no hay leads registrados en la base de datos. Usa el agente en el Backend para crear algunos.")
else:
    st.success(f"Total de leads registrados: {len(df)}")
    st.dataframe(df, use_container_width=True)