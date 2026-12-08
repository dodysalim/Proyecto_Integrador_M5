"""Barra lateral: umbrales estadísticos y segmentadores."""
import streamlit as st

from mlops_pipeline.src.dashboard.i18n import t
from mlops_pipeline.src.dashboard import config
from mlops_pipeline.src.dashboard.data import MonitoringData
from mlops_pipeline.src.dashboard.drift import DriftThresholds
from mlops_pipeline.src.dashboard.segments import SegmentSelection, apply_segments


def render_sidebar(data: MonitoringData):
    """Devuelve (umbrales, datos segmentados). Cada filtro se calcula sobre el anterior."""
    st.sidebar.title(t("⚙️ Configuración", "⚙️ Settings"))
    st.sidebar.markdown("---")
    lo, hi, default = config.P_VALUE_RANGE
    p_value = st.sidebar.slider(t("Nivel de Confianza (p-value)", "Significance level (p-value)"), lo, hi, default, format="%.3f", key="p_value_filter")
    lo, hi, default = config.PSI_RANGE
    psi = st.sidebar.slider(t("Umbral PSI (Alerta)", "PSI threshold (alert)"), lo, hi, default, key="psi_filter")

    st.sidebar.markdown("---")
    st.sidebar.subheader(t("🔎 Segmentadores (Filtros)", "🔎 Segment filters"))
    ref = data.reference
    if 'tipo_laboral' in ref.columns:
        options = list(ref['tipo_laboral'].dropna().unique())
        chosen = st.sidebar.multiselect(t("Tipo Laboral", "Employment type"), options=options, default=options, key="employment_filter")
        data = apply_segments(data, SegmentSelection(job_types=chosen))

    if 'edad_cliente' in data.reference.columns:
        both = (data.reference['edad_cliente'], data.current['edad_cliente'])
        lo, hi = int(min(s.min() for s in both)), int(max(s.max() for s in both))
        age = st.sidebar.slider(t("Rango de Edad", "Age range"), min_value=lo, max_value=hi, value=(lo, hi), key="age_filter")
        data = apply_segments(data, SegmentSelection(age_range=age))

    if 'tendencia_ingresos' in data.reference.columns:
        trends = list(config.INCOME_TRENDS)
        chosen = st.sidebar.multiselect(t("Tendencia Ingresos", "Income trend"), options=trends, default=trends, key="income_filter", format_func=lambda x: {"Creciente": t("Creciente", "Increasing"), "Estable": t("Estable", "Stable"), "Decreciente": t("Decreciente", "Decreasing")}[x])
        data = apply_segments(data, SegmentSelection(income_trends=chosen))

    st.sidebar.markdown("---")
    st.sidebar.info(t("Este dashboard compara los datos de entrenamiento (Referencia) con los datos más recientes (Actual) para detectar señales de degradación y realizar análisis multidimensional.",
                      "This dashboard compares training data (Reference) with more recent data (Current) to detect potential degradation and perform multidimensional analysis."))
    return DriftThresholds(p_value, psi), data
