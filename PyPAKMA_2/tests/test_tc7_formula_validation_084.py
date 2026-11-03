# -*- coding: utf-8 -*-
"""Kiem thu 3 loi validate cong thuc (scope animation) sua trong 0.8.4.

Loi cu (gui/input/formula_line_edit.py):
  1. `2**3` bi chan do "toan tu lien tiep" — trong khi `2^3` (doi thanh `**`
     o buoc 2) lai hop le. Phat muu `**` bi ham cua check toan tu kep.
  2. Ham la nhu `random()`/`foo(3)` bao nham "Variable ... isn't defined" —
     dan loi nguoi dung di tao BIEN thay vi ham.
  3. Ten thuoc tinh lang le tren vat duoc normalize rong ve __WIDGET__ nen
     `<oval1>.cccc` (prop khong ton tai) run IM LANG, khong bao loi.

Ket vong:
  1. `2**3`/`2^3` OK; `5++3`/`//` van chan do.
  2. Ham la -> WARN bao 'Function'.
  3. Getter sai (`getCenteX`, `getfoo`) -> WARN bao 'Property'; prop la chi
     WARN khi biet known_props cua vat (scene resolve duoc ten vat).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gui.input.formula_line_edit import (  # noqa: E402
    FormulaLineEdit, SEVERITY_OK, SEVERITY_WARN, SEVERITY_BLOCK,
)


def V(expr, scope="animation", **kw):
    return FormulaLineEdit.validate_formula(expr, set(), set(), scope, **kw)


# --- 1. Phep muu ** khong con bi coi la toan tu lien tiep -----------------
def test_power_operator_accepted():
    assert V("2**3")[2] == SEVERITY_OK
    assert V("2^3")[2] == SEVERITY_OK
    assert V("<a>.centerx ** 2")[2] == SEVERITY_OK


def test_real_double_operators_still_blocked():
    for bad in ["5++3", "5//3", "2**  *3"]:
        assert V(bad)[2] == SEVERITY_BLOCK, bad


# --- 2. Ham la duoc bao la HAM, khong phai BIEN ---------------------------
def test_unknown_function_reported_as_function():
    ok, msg, sev = V("random()")
    assert sev == SEVERITY_WARN and ok
    assert "Function" in msg and "random" in msg

    ok2, msg2, sev2 = V("foo(3)")
    assert sev2 == SEVERITY_WARN
    assert "Function" in msg2 and "foo" in msg2


def test_known_math_function_still_ok():
    assert V("sin(1)")[2] == SEVERITY_OK
    assert V("max(1,2)")[2] == SEVERITY_OK


def test_unknown_variable_still_reported_as_variable():
    _ok, msg, sev = V("abc")
    assert sev == SEVERITY_WARN and "Variable" in msg


# --- 3. Ten thuoc tinh tren vat ------------------------------------------
def test_valid_property_tokens_ok():
    for t in ["<a>.centerx", "<a>.centery", "<a>.width", "<a>.x",
              "<a>.startx", "<a>.middlex", "<a>.top", "<a>.topy",
              "<a>.center", "<a>.pos"]:
        assert V(t)[2] == SEVERITY_OK, t


def test_bad_getter_warns_even_without_scene():
    # `get*` duoc normalize thuy nen AST khong phat hiên -> so voi getter that.
    for t in ["<oval1>.getCenteX()", "<oval1>.getfoo()"]:
        ok, msg, sev = V(t)
        assert sev == SEVERITY_WARN and ok, t
        assert "Property" in msg, t


def test_good_getter_ok():
    assert V("<oval1>.getCenterX()")[2] == SEVERITY_OK
    assert V("<oval1>.isVisible()")[2] == SEVERITY_OK


def test_bogus_property_warns_when_known_props_given():
    # Scene resolve duoc oval1 -> known_props = tap token cua no.
    kp = {"centerx", "centery", "x", "y", "width", "height"}
    assert V("<oval1>.cccc", known_props=kp)[2] == SEVERITY_WARN
    assert V("<oval1>.centerx", known_props=kp)[2] == SEVERITY_OK


def test_bogus_property_lenient_when_no_known_props():
    # Khong co scene -> khong duoc bao nham prop cua vat la (false positive).
    assert V("<oval1>.cccc")[2] == SEVERITY_OK


# --- Regression: cac loi cu van phai bi chan ------------------------------
def test_syntax_errors_still_blocked():
    for bad in ["sin(", "x +", "3 + * 4", "(1+2", "1+)", "<oval1>..x"]:
        assert V(bad)[2] == SEVERITY_BLOCK, bad
