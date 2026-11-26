import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

DB_PATH = Path("data/sla_monitor.db")

st.set_page_config(
    page_title="Fintech API & Interoperability SLA Monitor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Estilos sutiles para tarjetas KPI
st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-top: 2px solid #38bdf8;
        padding: 14px 18px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=5)
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    if not DB_PATH.exists():
        return pd.DataFrame(), pd.DataFrame()

    with sqlite3.connect(DB_PATH) as conn:
        checks_df = pd.read_sql_query(
            "SELECT * FROM health_checks ORDER BY timestamp DESC LIMIT 2000",
            conn,
        )
        alerts_df = pd.read_sql_query(
            "SELECT * FROM sla_alerts ORDER BY timestamp DESC LIMIT 500",
            conn,
        )

    if not checks_df.empty:
        checks_df["timestamp"] = pd.to_datetime(checks_df["timestamp"])
    if not alerts_df.empty:
        alerts_df["timestamp"] = pd.to_datetime(alerts_df["timestamp"])

    return checks_df, alerts_df


st.title("📊 Fintech API & Interoperability SLA Monitor")
st.caption(
    "Tablero ejecutivo de observabilidad, cumplimiento de SLAs y salud de contratos JSON entre plataformas."
)

checks_df, alerts_df = load_data()

if checks_df.empty:
    st.warning(
        "Aún no hay registros en data/sla_monitor.db. Ejecutá python -m monitor.worker para recolectar métricas."
    )
    st.stop()

# Sidebar: Filtros y actualización
with st.sidebar:
    st.header("Filtros Operativos")
    services_list = sorted(checks_df["service_name"].unique().tolist())
    selected_services = st.multiselect(
        "Servicios monitoreados",
        options=services_list,
        default=services_list,
    )

    if st.button("🔄 Actualizar métricas ahora", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("**Reglas de SLA configuradas:**")
    st.markdown(
        """
        - OMS-Router: < 500 ms
        - Mobile-BFF: < 600 ms
        - Onboarding-Sync-Bridge: < 750 ms
        - DolarAPI-External: < 1500 ms
        """
    )

filtered_checks = checks_df[checks_df["service_name"].isin(selected_services)].copy()
filtered_alerts = (
    alerts_df[alerts_df["service_name"].isin(selected_services)].copy()
    if not alerts_df.empty
    else pd.DataFrame()
)

# 1. Semáforo de último estado por servicio
st.subheader("Estado Actual por Integración")
latest_per_service = (
    filtered_checks.sort_values("timestamp")
    .groupby("service_name", as_index=False)
    .last()
)

status_cols = st.columns(len(latest_per_service))
status_badge = {
    "HEALTHY": "🟢 OPERATIONAL",
    "DEGRADED": "🟡 LATENCY WARN",
    "CONTRACT_ERROR": "🟠 SCHEMA ERROR",
    "DOWN": "🔴 DOWN (5xx)",
}

for idx, row in latest_per_service.iterrows():
    with status_cols[idx]:
        badge = status_badge.get(row["status"], row["status"])
        st.metric(
            label=row["service_name"],
            value=f"{row['latency_ms']:.0f} ms",
            delta=badge,
            delta_color="off",
        )

st.divider()

# 2. KPIs Ejecutivos Globales
st.subheader("Indicadores Clave de Desempeño (KPIs)")
total_reqs = len(filtered_checks)
healthy_http = (filtered_checks["status_code"] == 200).sum()
uptime_pct = (healthy_http / total_reqs * 100) if total_reqs else 0.0
sla_pct = (filtered_checks["sla_compliant"].mean() * 100) if total_reqs else 0.0
avg_latency = filtered_checks["latency_ms"].mean()
p95_latency = filtered_checks["latency_ms"].quantile(0.95)
total_alerts = len(filtered_alerts)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Uptime HTTP (200 OK)", f"{uptime_pct:.1f}%", f"{total_reqs} checks")
k2.metric("Cumplimiento de SLA", f"{sla_pct:.1f}%", "Latencia + Contrato")
k3.metric("Latencia Promedio", f"{avg_latency:.0f} ms")
k4.metric("Latencia P95", f"{p95_latency:.0f} ms", "Percentil 95")
k5.metric("Alertas Registradas", f"{total_alerts}", "Incidentes / Desvíos")

# 3. Gráficos de Tendencia y Distribución
col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("Evolución de Latencia por Servicio (ms)")
    fig_latency = px.line(
        filtered_checks.sort_values("timestamp"),
        x="timestamp",
        y="latency_ms",
        color="service_name",
        markers=True,
        labels={
            "timestamp": "Hora (UTC)",
            "latency_ms": "Latencia (ms)",
            "service_name": "Servicio",
        },
        template="plotly_dark",
    )
    fig_latency.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.5)",
        margin=dict(l=10, r=10, t=20, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    st.plotly_chart(fig_latency, use_container_width=True)

with col_right:
    st.subheader("Distribución de Resultados")
    status_counts = filtered_checks["status"].value_counts().reset_index()
    status_counts.columns = ["Estado", "Cantidad"]
    color_map = {
        "HEALTHY": "#10b981",
        "DEGRADED": "#f59e0b",
        "CONTRACT_ERROR": "#f97316",
        "DOWN": "#ef4444",
    }
    fig_pie = px.pie(
        status_counts,
        names="Estado",
        values="Cantidad",
        hole=0.55,
        color="Estado",
        color_discrete_map=color_map,
        template="plotly_dark",
    )
    fig_pie.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# 4. Bitácora de Alertas e Incidentes
st.subheader("🚨 Bitácora de Alertas e Incidentes SLA")
if filtered_alerts.empty:
    st.success("Sin incidentes registrados para los servicios seleccionados.")
else:
    st.dataframe(
        filtered_alerts[["timestamp", "service_name", "severity", "alert_type", "message"]],
        use_container_width=True,
        hide_index=True,
    )

# 5. Últimos Health Checks crudos
with st.expander("Ver registros crudos de monitoreo (últimos 50 checks)"):
    st.dataframe(
        filtered_checks[
            [
                "timestamp",
                "service_name",
                "method",
                "status_code",
                "latency_ms",
                "schema_valid",
                "sla_compliant",
                "status",
                "error_detail",
            ]
        ].head(50),
        use_container_width=True,
        hide_index=True,
    )
