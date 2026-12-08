"""Regression coverage for the Spanish/English presentation layer."""
from contextvars import copy_context

import pandas as pd

from mlops_pipeline.src.dashboard import charts
from mlops_pipeline.src.dashboard.i18n import dataset_label, set_language, t


def test_language_defaults_and_preserves_original_values():
    set_language("es")
    assert t("Saludable", "Healthy") == "Saludable"
    assert dataset_label("Referencia") == "Referencia"
    assert dataset_label("edad_cliente") == "edad_cliente"
    set_language("en")
    try:
        assert t("Saludable", "Healthy") == "Healthy"
        assert dataset_label("Referencia") == "Reference"
        assert dataset_label("edad_cliente") == "edad_cliente"
    finally:
        set_language("es")


def test_language_isolated_from_other_contexts():
    set_language("es")
    ctx = copy_context()
    ctx.run(set_language, "en")
    assert ctx.run(t, "Hola", "Hello") == "Hello"
    assert t("Hola", "Hello") == "Hola"


def test_plot_labels_change_without_mutating_original_data():
    ref = pd.Series([0, 1, 1])
    curr = pd.Series([0, 0, 1])
    set_language("en")
    try:
        fig = charts.target_distribution(ref, curr)
        assert {trace.name for trace in fig.data} == {"Reference", "Current"}
        assert fig.layout.xaxis.title.text == "Class"
        assert ref.tolist() == [0, 1, 1]
        assert curr.tolist() == [0, 0, 1]
    finally:
        set_language("es")
    assert {trace.name for trace in charts.target_distribution(ref, curr).data} == {"Referencia", "Actual"}


def _fixture_app():
    import pandas as pd
    from mlops_pipeline.src.dashboard.app import run

    def load():
        ref = pd.DataFrame({
            "edad_cliente": list(range(25, 33)),
            "ingreso": [100, 200, 300, 400, 500, 600, 700, 800],
            "otro": [3, 5, 8, 4, 8, 5, 6, 7],
            "tipo_laboral": ["A", "B"] * 4,
            "tendencia_ingresos": ["Creciente", "Estable"] * 4,
        })
        y = pd.Series([0, 1] * 4)
        return ref, ref.iloc[:5].copy(), y, y.iloc[:5]

    class Monitor:
        def __init__(self, ref, curr):
            pass

        def run_all_checks(self):
            return {
                "ks_test": {"edad_cliente": {"ks_statistic": 0.2, "p_value": 0.5}},
                "psi_numeric": {"edad_cliente": 0.1},
                "chi_square": {"tipo_laboral": {"chi2_statistic": 0.2, "p_value": 0.5}},
            }

    run(load, Monitor)


def test_dashboard_renders_both_languages():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_function(_fixture_app, default_timeout=60).run()
    assert not app.exception
    assert any("Estado de Salud" in x.value for x in app.header)
    app.sidebar.radio(key="ui_language").set_value("en").run()
    assert not app.exception
    assert any("Model Health" in x.value for x in app.header)
    assert any("Correlation Analysis" in x.value for x in app.header)
