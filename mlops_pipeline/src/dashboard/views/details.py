"""Sección 2: tablas de drift y comparación visual por variable."""
import numpy as np
import pandas as pd
import streamlit as st

from mlops_pipeline.src.dashboard.i18n import t
from mlops_pipeline.src.dashboard import charts, config
from mlops_pipeline.src.dashboard.drift import categorical_summary, is_valid_category, numeric_summary


def _highlight(df):
    if df.empty:
        return df
    return df.style.map(lambda x: 'color: #FF6B6B; font-weight: bold' if 'DRIFT' in str(x) else 'color: #3FB68B',
                        subset=['Estado']).relabel_index([t(str(x), 'Status' if x == 'Estado' else str(x)) for x in df.columns], axis=1)


def _numeric_comparison(data, var):
    left, right = st.columns(2)
    with left:
        st.markdown(t("**Distribución Acumulada (ECDF)**", "**Cumulative Distribution (ECDF)**"))
        st.plotly_chart(charts.ecdf(data.reference[var], data.current[var]), use_container_width=True)
    with right:
        st.markdown(t("**Gráfico de violín (densidad + caja)**", "**Violin Plot (density + box)**"))
        st.plotly_chart(charts.violin(data.reference[var], data.current[var]), use_container_width=True)

    st.markdown(t("**Interacción Multivariable (3D Scatter)**", "**Multivariate Interaction (3D Scatter)**"))
    nums = data.reference.select_dtypes(include=[np.number]).columns.tolist()
    if len(nums) > 2:
        var2 = nums[1] if nums[1] != var else nums[0]
        var3 = nums[2] if nums[2] != var else nums[0]
        idx = np.random.choice(len(data.reference), min(config.SAMPLE_SIZE, len(data.reference)), replace=False)
        sample = data.reference.iloc[idx].copy()
        sample['Color'] = data.y_reference.iloc[idx].astype(str).values
        st.plotly_chart(charts.scatter_3d(sample, var, var2, var3, 'Color',
                                          t(f"Interacción 3D: {var} vs {var2} vs {var3}", f"3D Interaction: {var} vs {var2} vs {var3}")), use_container_width=True)


def category_proportions(data, var, top_n=config.TOP_CATEGORIES) -> pd.DataFrame:
    frames = []
    for df, name in ((data.reference, 'Referencia'), (data.current, 'Actual')):
        clean = df[df[var].apply(is_valid_category)]
        counts = clean[var].astype(str).value_counts(normalize=True).head(top_n).reset_index()
        counts.columns = [var, 'Proporción']
        counts['Dataset'] = name
        frames.append(counts)
    return pd.concat(frames)


def render_details(results, thresholds, drifted, data):
    st.markdown("---")
    st.header(t("2. Análisis Detallado", "2. Detailed Analysis"))
    tab_num, tab_cat, tab_viz = st.tabs([t("📊 Variables Numéricas", "📊 Numerical Features"), t("📋 Variables Categóricas", "📋 Categorical Features"),
                                         t("📈 Visualización Comparativa", "📈 Comparative Visualization")])
    with tab_num:
        st.subheader(t("Métricas de Drift Numérico (KS & PSI)", "Numerical Drift Metrics (KS & PSI)"))
        st.dataframe(_highlight(numeric_summary(results, thresholds)), use_container_width=True)
    with tab_cat:
        st.subheader(t("Test de Chi-Cuadrado", "Chi-Square Test"))
        if not results['chi_square']:
            st.info(t("No hay variables categóricas para analizar.", "No categorical features to analyze."))
        else:
            st.dataframe(_highlight(categorical_summary(results, thresholds)), use_container_width=True)
    with tab_viz:
        st.subheader(t("3.1. Comparación Visual Detallada", "3.1. Detailed Visual Comparison"))
        columns = data.reference.columns.tolist()
        default = columns.index(drifted[0]) if drifted and drifted[0] in columns else 0
        with st.columns([1, 2])[0]:
            var = st.selectbox(t("Seleccionar Variable Principal", "Select Main Feature"), columns, index=default, key="main_feature")
        if var in data.reference.select_dtypes(include=[np.number]).columns:
            _numeric_comparison(data, var)
        else:
            st.markdown(t(f"**Distribución de Categorías: {var}**", f"**Category Distribution: {var}**"))
            st.plotly_chart(charts.category_proportions(category_proportions(data, var), var), use_container_width=True)
