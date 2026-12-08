"""Sección 1: estado de salud, drift del objetivo y alertas."""
import streamlit as st

from mlops_pipeline.src.dashboard.i18n import t
from mlops_pipeline.src.dashboard import charts, config
from mlops_pipeline.src.dashboard.drift import drift_score, health_status, target_deviation


def render_health(results, drifted, data):
    st.header(t("1. Estado de Salud del Modelo", "1. Model Health Status"))
    status = health_status(drift_score(len(drifted), results))
    col1, _, col3, col4 = st.columns(4)
    col1.metric(t("Variables Numéricas", "Numerical Features"), len(results['ks_test']))
    col1.metric(t("Variables Categóricas", "Categorical Features"), len(results['chi_square']))
    col3.metric(t("Variables con Drift", "Features with Drift"), len(drifted), delta_color="inverse")
    color = config.STATUS_COLORS[status.level]
    col4.markdown(f"<div class='status-pill' style='border-color:{color}; color:{color}'>{t(status.label, {"ok": "Healthy 🟢", "warning": "Warning 🟡", "critical": "Critical 🔴"}[status.level])}</div>",
                  unsafe_allow_html=True)

    st.markdown("---")
    st.header(t("1.1 Análisis del Objetivo (Target Drift)", "1.1 Target Drift Analysis"))
    left, right = st.columns([1, 2])
    with left:
        st.info(t(f"Distribución de la Variable Objetivo: '{config.TARGET}'", f"Target Variable Distribution: '{config.TARGET}'"))
        diff = target_deviation(data.y_reference, data.y_current)
        st.metric(t("Máxima Desviación (Clases)", "Maximum Deviation (Classes)"), f"{diff:.2%}",
                  delta=f"{'⚠️ Drift' if diff > config.TARGET_DRIFT_LIMIT else t('Estable', 'Stable')}", delta_color="inverse")
    with right:
        st.plotly_chart(charts.target_distribution(data.y_reference, data.y_current), use_container_width=True)

    if drifted:
        st.error(t(f"⚠️ **Drift Detectado**: {', '.join(drifted)}", f"⚠️ **Drift Detected**: {', '.join(drifted)}"))
        with st.expander(t("🔍 Ver Detalles y Recomendaciones", "🔍 View Details and Recommendations"), expanded=True):
            st.markdown(t(f"""
            **Diagnóstico:**
            - Se ha detectado un cambio significativo en la distribución de **{len(drifted)}** variables de entrada.
            - Esto puede indicar cambios en el comportamiento de los clientes o problemas en la recolección de datos.

            **Acciones Recomendadas:**
            1.  **Investigar Fuente**: Validar pipelines de datos e ingesta.
            2.  **Evaluar Impacto**: Verificar si el rendimiento del modelo (Accuracy/F1) ha decaído en el set actual.
            3.  **Reentrenar**: Si el drift es legítimo, incorporar los datos recientes al entrenamiento y validar una nueva versión.
            """, f"""
            **Diagnosis:**
            - A significant distribution shift was detected in **{len(drifted)}** input features.
            - This may indicate customer behavior changes or data collection issues.

            **Recommended Actions:**
            1. **Investigate the source**: Validate ingestion and data pipelines.
            2. **Assess impact**: Check whether model performance (Accuracy/F1) has declined on current data.
            3. **Retrain**: If the shift is legitimate, incorporate recent training data and validate a new version.
            """))
    else:
        st.success(t("✅ El modelo opera dentro de los parámetros estables.", "✅ The model is operating within stable parameters."))
