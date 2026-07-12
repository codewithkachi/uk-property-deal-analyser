import pytest

from property_analyser.db import render_sql


def test_placeholders_are_substituted():
    out = render_sql("SELECT * FROM t WHERE y = {{YEAR}}", {"YEAR": 2025})
    assert out == "SELECT * FROM t WHERE y = 2025"


def test_repeated_placeholder():
    out = render_sql("{{A}} + {{A}}", {"A": 1})
    assert out == "1 + 1"


def test_missing_placeholder_raises():
    with pytest.raises(ValueError, match="Unsubstituted"):
        render_sql("SELECT {{NOT_PROVIDED}}", {})
