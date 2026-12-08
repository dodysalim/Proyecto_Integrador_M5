"""Sección 5: correlaciones con el objetivo y matrices de correlación."""
import numpy as np
import streamlit as st

from mlops_pipeline.src.dashboard.i18n import t
from mlops_pipeline.src.dashboard import charts


def render_correlations(data):
    st.markdown("---")
    st.header(t("5. Análisis de Correlaciones", "5. Correlation Analysis"))
    numeric = data.reference.select_dtypes(include=[np.number])
    if numeric.empty:
        st.info(t("No hay suficientes variables numéricas para correlación.", "Not enough numerical variables for correlation."))
        return
    try:
        corrs = numeric.assign(TARGET=data.y_reference.values).corr()['TARGET'].drop('TARGET').sort_values(ascending=False)
        st.subheader(t("Importancia de Variables (Correlación con Target)", "Feature Importance (Target Correlation)"))
        st.plotly_chart(charts.importance(corrs), use_container_width=True)
    except (TypeError, ValueError):
        st.warning(t("No se pudo calcular correlación con target (tipo de dato incompatible).", "Could not calculate target correlation (incompatible data type)."))

    left, right = st.columns(2)
    with left:
        st.subheader(t("Matriz Correlación (Referencia)", "Correlation Matrix (Reference)"))
        st.plotly_chart(charts.correlation_heatmap(numeric.corr()), use_container_width=True)
    with right:
        st.subheader(t("Matriz Correlación (Actual)", "Correlation Matrix (Current)"))
        st.plotly_chart(charts.correlation_heatmap(data.current[numeric.columns].corr()), use_container_width=True)
