"""UI language only; original training data and statistical results stay unchanged."""

from contextvars import ContextVar

_language: ContextVar[str] = ContextVar("dashboard_language", default="es")


def set_language(language: str) -> None:
    """Set language for the current Streamlit render, not other user sessions."""
    _language.set("en" if language == "en" else "es")


def t(es: str, en: str) -> str:
    return en if _language.get() == "en" else es


def dataset_label(value: str) -> str:
    return {
        "Referencia": t("Referencia", "Reference"),
        "Actual": t("Actual", "Current"),
        "Ref": t("Ref", "Ref"),
        "Act": t("Act", "Current"),
    }.get(value, value)
