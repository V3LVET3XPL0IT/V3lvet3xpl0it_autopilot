"""Dashboard de leads de V3lvet3xpl0it Autopilot.

Arranque (desde esta carpeta, donde está leads.db):
    streamlit run dashboard.py
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DB_NAME = "leads.db"  # Misma ruta relativa que usa app.py
QUERY = "SELECT id, name, email, source, created_at FROM leads ORDER BY created_at DESC"
NO_SOURCE = "Sin fuente"

st.set_page_config(
    page_title="V3lvet3xpl0it Autopilot · Leads",
    page_icon="📊",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px; }
        h1 { font-weight: 700; letter-spacing: -0.5px; }
        h2, h3 { font-weight: 600; }
        [data-testid="stMetricValue"] { font-size: 2rem; }
        [data-testid="stSidebar"] { border-right: 1px solid rgba(128, 128, 128, 0.2); }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------------------------------
# Datos
# --------------------------------------------------------------------------
def load_leads():
    """Lee los leads de SQLite. Devuelve (DataFrame | None, mensaje_de_error | None).

    Abre la base en modo solo lectura: nunca la crea ni modifica.
    """
    db_path = Path(DB_NAME)
    if not db_path.is_file():
        return None, (
            f"No se encontró la base de datos `{DB_NAME}` en `{Path.cwd()}`. "
            "Ejecuta `streamlit run dashboard.py` desde la carpeta del proyecto "
            "y arranca el backend (`app.py`) para que se cree."
        )

    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True)) as conn:
            df = pd.read_sql_query(QUERY, conn)
    except (sqlite3.Error, pd.errors.DatabaseError) as exc:
        return None, (
            f"No se pudo leer la tabla `leads` de `{DB_NAME}`. "
            f"Verifica que el backend ya la haya creado. Detalle: {exc}"
        )
    return df, None


def prepare(df):
    """Normaliza columnas. created_at en SQLite (CURRENT_TIMESTAMP) está en UTC;
    se convierte a la hora local de esta máquina."""
    df = df.copy()
    df["source"] = df["source"].fillna("").astype(str).str.strip().replace("", NO_SOURCE)

    ts = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    local_tz = datetime.now().astimezone().tzinfo
    df["created_at"] = ts.dt.tz_convert(local_tz).dt.tz_localize(None)
    df["day"] = df["created_at"].dt.normalize()
    return df


def metric_grid(counts, per_row=4):
    """Muestra una tarjeta por fuente, en filas de `per_row` columnas."""
    items = list(counts.items())
    for start in range(0, len(items), per_row):
        cols = st.columns(per_row)
        for col, (source, total) in zip(cols, items[start:start + per_row]):
            col.metric(str(source), int(total), border=True)


# --------------------------------------------------------------------------
# Encabezado y refresco
# --------------------------------------------------------------------------
title_col, button_col = st.columns([5, 1], vertical_alignment="center")
with title_col:
    st.title("📊 Dashboard de Leads")
    st.caption("V3lvet3xpl0it Autopilot · Seguimiento de leads captados por el agente")
with button_col:
    # Al pulsar, Streamlit vuelve a ejecutar el script y se relee la base.
    st.button("🔄 Refrescar datos", width="stretch", type="primary")

raw_df, error = load_leads()
loaded_at = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

if error:
    st.error(error)
    st.stop()

if raw_df.empty:
    st.info(
        "Aún no hay leads registrados en la base de datos. "
        "Usa el agente en el backend para crear algunos y pulsa **Refrescar datos**."
    )
    st.caption(f"Última lectura: {loaded_at}")
    st.stop()

df = prepare(raw_df)
today = pd.Timestamp.now().normalize()

# --------------------------------------------------------------------------
# Métricas (sobre todos los leads, sin filtros)
# --------------------------------------------------------------------------
source_counts = df["source"].value_counts()
leads_today = int((df["day"] == today).sum())

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total de leads", len(df), border=True)
m2.metric("Leads de hoy", leads_today, border=True)
m3.metric("Fuentes distintas", int(source_counts.size), border=True)
m4.metric(
    "Fuente principal",
    str(source_counts.index[0]),
    f"{int(source_counts.iloc[0])} leads",
    delta_color="off",
    border=True,
)

st.subheader("Leads por fuente")
metric_grid(source_counts)

st.divider()

# --------------------------------------------------------------------------
# Filtros (barra lateral): afectan a la gráfica, la tabla y el CSV
# --------------------------------------------------------------------------
with st.sidebar:
    st.header("🔎 Filtros")

    search = st.text_input("Buscar", placeholder="Nombre o correo…").strip()

    all_sources = sorted(df["source"].unique())
    selected_sources = st.multiselect(
        "Fuente", options=all_sources, default=all_sources,
        help="Quita fuentes para ocultarlas.",
    )

    valid_days = df["day"].dropna()
    date_range = None
    min_day = max_day = None
    if not valid_days.empty:
        min_day, max_day = valid_days.min().date(), valid_days.max().date()
        date_range = st.date_input(
            "Rango de fechas",
            value=(min_day, max_day),
            min_value=min_day,
            max_value=max_day,
        )

    st.caption(f"Última lectura: {loaded_at}")

filtered = df.copy()

if search:
    # regex=False: el texto del usuario se trata como texto literal.
    name_match = filtered["name"].fillna("").str.contains(search, case=False, regex=False)
    email_match = filtered["email"].fillna("").str.contains(search, case=False, regex=False)
    filtered = filtered[name_match | email_match]

filtered = filtered[filtered["source"].isin(selected_sources)]

if date_range is not None:
    if isinstance(date_range, (tuple, list)):
        if len(date_range) == 2:
            start_day, end_day = date_range
        elif len(date_range) == 1:  # el usuario aún está eligiendo el segundo día
            start_day = end_day = date_range[0]
        else:
            start_day = end_day = None
    else:
        start_day = end_day = date_range
    if start_day is not None and end_day is not None:
        in_range = (filtered["day"] >= pd.Timestamp(start_day)) & (
            filtered["day"] <= pd.Timestamp(end_day)
        )
        filtered = filtered[in_range]

date_filter_active = False
if date_range is not None and min_day is not None:
    if isinstance(date_range, (tuple, list)):
        if len(date_range) == 2 and all(day is not None for day in date_range):
            date_filter_active = (date_range[0], date_range[1]) != (min_day, max_day)
        elif len(date_range) == 1 and date_range[0] is not None:
            # El usuario ya eligió un día y aún no el segundo.
            date_filter_active = True
    else:
        date_filter_active = True

filters_active = (
    bool(search)
    or len(selected_sources) < len(all_sources)
    or date_filter_active
)

# --------------------------------------------------------------------------
# Gráfica: leads por día y por fuente
# --------------------------------------------------------------------------
st.subheader("Leads por día y por fuente")

if filtered.empty:
    st.warning(
        "Ningún lead coincide con los filtros actuales. "
        "Ajusta la búsqueda, las fuentes o el rango de fechas."
    )
else:
    chart_df = (
        filtered.dropna(subset=["day"])
        .groupby(["day", "source"])
        .size()
        .reset_index(name="leads")
    )
    if chart_df.empty:
        st.info("Los leads filtrados no tienen una fecha válida para graficar.")
    else:
        chart = (
            alt.Chart(chart_df)
            .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("day:T", title="Día", timeUnit="yearmonthdate"),
                y=alt.Y("leads:Q", title="Leads", axis=alt.Axis(tickMinStep=1)),
                color=alt.Color("source:N", title="Fuente"),
                tooltip=[
                    alt.Tooltip("day:T", title="Día", format="%d/%m/%Y"),
                    alt.Tooltip("source:N", title="Fuente"),
                    alt.Tooltip("leads:Q", title="Leads"),
                ],
            )
            .properties(height=340)
        )
        st.altair_chart(chart, width="stretch")

st.divider()

# --------------------------------------------------------------------------
# Tabla + exportación CSV
# --------------------------------------------------------------------------
head_col, export_col = st.columns([4, 1], vertical_alignment="center")
with head_col:
    st.subheader("Detalle de leads")
    if filters_active:
        st.caption(f"Mostrando {len(filtered)} de {len(df)} leads (filtros activos).")
    else:
        st.caption(f"Mostrando todos los leads ({len(df)}).")

table_df = filtered[["id", "name", "email", "source", "created_at"]]

with export_col:
    csv_bytes = table_df.to_csv(index=False).encode("utf-8-sig")  # utf-8-sig: Excel
    st.download_button(
        "⬇️ Exportar CSV",
        data=csv_bytes,
        file_name=f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        width="stretch",
        disabled=table_df.empty,
        help="Descarga solo los leads visibles con los filtros actuales.",
    )

if table_df.empty:
    st.warning("No hay leads para mostrar con los filtros actuales.")
else:
    st.dataframe(
        table_df,
        width="stretch",
        hide_index=True,
        column_config={
            "id": st.column_config.NumberColumn("ID", width="small"),
            "name": st.column_config.TextColumn("Nombre"),
            "email": st.column_config.TextColumn("Correo"),
            "source": st.column_config.TextColumn("Fuente"),
            "created_at": st.column_config.DatetimeColumn(
                "Fecha de registro", format="DD/MM/YYYY HH:mm"
            ),
        },
    )
