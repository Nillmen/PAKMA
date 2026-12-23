"""
Nguon su that duy nhat (Single Source of Truth) cho quyet dinh che do chay
mo phong (`scriptMode`: auto | ode | script) va tu dong sinh kich ban PASCL.

Tach rieng o tang `pme/` (0 phu thuoc Qt/gui) de `PMEEngine`, `MainView` va
`ScriptView` dung chung mot luong duy nhat thay vi lap lai dieu kien o 3 noi.
"""
from typing import Any, Optional

from util.constants import (
    ATTR_AUTO_SCRIPT,
    ATTR_EVENT_RULES,
    ATTR_ONCHANGE_SCRIPT,
    ATTR_SCRIPT_MODE,
    ATTR_SETUP_SCRIPT,
    ATTR_SUBS_SCRIPT,
    ATTR_TIDYUP_SCRIPT,
    ATTR_UPDATE_SCRIPT,
    SCRIPT_MODE_AUTO,
    SCRIPT_MODE_ODE,
    SCRIPT_MODE_SCRIPT,
    VALID_SCRIPT_MODES,
)

RUN_MODE_ODE = "ode"
RUN_MODE_SCRIPT = "script"
RUN_MODE_INTERACTIVE = "interactive"


def _get_settings_bool(settings: Any, key: str, default: bool) -> bool:
    if settings is None:
        return default
    if hasattr(settings, "get_bool"):
        return bool(settings.get_bool(key, default))
    val = settings.get(key, default) if hasattr(settings, "get") else default
    if isinstance(val, str):
        return val.strip().lower() in ("true", "1", "yes")
    return bool(val)


def _get_settings_str(settings: Any, key: str, default: str = "") -> str:
    if settings is None:
        return default
    val = settings.get(key, default) if hasattr(settings, "get") else default
    return str(val or "").strip()


def get_script_mode(doc: Any) -> str:
    """Tra ve che do chay hop le ('auto' | 'ode' | 'script'), mac dinh 'auto'."""
    settings = getattr(doc, "settings", None) if doc is not None else None
    raw = _get_settings_str(settings, ATTR_SCRIPT_MODE, SCRIPT_MODE_AUTO).lower()
    return raw if raw in VALID_SCRIPT_MODES else SCRIPT_MODE_AUTO


def has_pm_widgets(doc: Any) -> bool:
    """Du an co it nhat 1 khoi mo hinh vi phan PM (tab Model) hay khong."""
    model = getattr(doc, "model", None) if doc is not None else None
    return bool(getattr(model, "widgets", None))


def has_active_data_table(doc: Any) -> bool:
    """Du an co bang du lieu import dang bat o tab Model hay khong."""
    if doc is None:
        return False
    from model.data_table import load_model_data_table
    tbl = load_model_data_table(doc)
    return bool(tbl is not None and tbl.is_active())


def has_pascl_onchange(doc: Any) -> bool:
    """Du an co it nhat 1 animation widget gan kich ban su kien PASCL (onChange)."""
    elements = getattr(doc, "animation_elements", None) if doc is not None else None
    if not elements:
        return False
    for elem in elements:
        if not hasattr(elem, "get"):
            continue
        body = elem.get(ATTR_ONCHANGE_SCRIPT) or elem.get("onChangeScript")
        if body and str(body).strip():
            return True
    return False


def has_extension_scripts(doc: Any, *, include_all: bool = False) -> bool:
    """Kiem tra cac o Extensions (mac dinh: setupScript / updateScript)."""
    settings = getattr(doc, "settings", None) if doc is not None else None
    if settings is None:
        return False
    keys = (
        (ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT, ATTR_TIDYUP_SCRIPT, ATTR_SUBS_SCRIPT)
        if include_all
        else (ATTR_SETUP_SCRIPT, ATTR_UPDATE_SCRIPT)
    )
    return any(bool(_get_settings_str(settings, k)) for k in keys)


def should_auto_generate_script(doc: Any) -> bool:
    """Co nen tu dong sinh kich ban PASCL tu mo hinh / onChange truoc khi chay/bien dich?

    - Neu autoScript tat -> False (giu nguyen kich ban thu cong).
    - Neu co PM widget -> True.
    - Neu khong co PM widget nhung co onChange PASCL hoac Extensions -> True
      (het loi du an thuan tuong tac bi bo qua khong sinh script).
    - Du an cu khong co PM, khong onChange, khong Extensions (vd sinusbommel.pap
      tu viet __SCRIPT__) -> False de khong ghi de kich ban thu cong.
    """
    if doc is None or has_active_data_table(doc):
        return False
    settings = getattr(doc, "settings", None)
    if not _get_settings_bool(settings, ATTR_AUTO_SCRIPT, True):
        return False
    return (
        has_pm_widgets(doc)
        or has_pascl_onchange(doc)
        or has_extension_scripts(doc, include_all=True)
    )


def auto_generate_script(doc: Any) -> Optional[str]:
    """Sinh va cap nhat `doc.script_content` neu `should_auto_generate_script(doc)`.
    Tra ve chuoi kich ban vua sinh, hoac None neu khong sinh."""
    if not should_auto_generate_script(doc):
        return None
    from pme.pms_script_generator import PMScriptGenerator

    gen = PMScriptGenerator(doc)
    script = gen.generate_script()
    if script and script.strip():
        doc.script_content = script
        return script
    return None


def is_script_driven(doc: Any) -> bool:
    """Xac dinh du an chay bang may ao PASCL (True) hay bo giai ODE Python (False).

    - `scriptMode == 'ode'`    -> luon False.
    - `scriptMode == 'script'` -> True neu co `script_content`.
    - `scriptMode == 'auto'`   -> hanh vi tu dong:
        * Khong co script_content -> False
        * autoScript tat          -> True
        * Co setupScript / updateScript -> True
        * Co onChange PASCL (ATTR_ONCHANGE_SCRIPT) -> True (khong can setupAnimation gia)
        * Khong co PM widget      -> True
        * Con lai (co PM + autoScript bat, khong onChange/setup/update) -> False (ODE)
    """
    if doc is None:
        return False

    mode = get_script_mode(doc)
    if mode == SCRIPT_MODE_ODE:
        return False

    script_content = getattr(doc, "script_content", "") or ""
    has_script = bool(script_content.strip())
    if not has_script:
        return False

    if mode == SCRIPT_MODE_SCRIPT:
        return True

    if has_active_data_table(doc):
        return False

    settings = getattr(doc, "settings", None)
    if not _get_settings_bool(settings, ATTR_AUTO_SCRIPT, True):
        return True

    if has_extension_scripts(doc, include_all=False):
        return True

    if has_pascl_onchange(doc):
        return True

    return not has_pm_widgets(doc)


def is_manual_script(
    doc: Any,
    *,
    auto_script: Optional[bool] = None,
    script_mode: Optional[str] = None,
) -> bool:
    """True khi dự án chạy kịch bản PASCL thủ công (không tự sinh từ Calculation tab).

    Cho phép truyền `auto_script` / `script_mode` đang chọn trên UI (chưa bấm OK)
    để `ProjectOptionsDialog` phản ánh trực tiếp trạng thái tab Calculation.
    """
    if doc is None:
        return False
    if auto_script is None and script_mode is None:
        return is_script_driven(doc) and not should_auto_generate_script(doc)
    script_content = getattr(doc, "script_content", "") or ""
    if not script_content.strip():
        return False
    settings = getattr(doc, "settings", None)
    eff_mode = (script_mode or get_script_mode(doc)).strip().lower()
    if eff_mode not in VALID_SCRIPT_MODES:
        eff_mode = SCRIPT_MODE_AUTO
    if eff_mode == SCRIPT_MODE_ODE:
        return False
    eff_auto = (
        bool(auto_script)
        if auto_script is not None
        else _get_settings_bool(settings, ATTR_AUTO_SCRIPT, True)
    )
    has_table = has_active_data_table(doc)
    if eff_mode == SCRIPT_MODE_AUTO and has_table:
        return False
    has_pm = has_pm_widgets(doc)
    has_oc = has_pascl_onchange(doc)
    would_script = (
        eff_mode == SCRIPT_MODE_SCRIPT
        or not eff_auto
        or has_extension_scripts(doc, include_all=False)
        or has_oc
        or not has_pm
    )
    would_autogen = (
        eff_auto
        and not has_table
        and (has_pm or has_oc or has_extension_scripts(doc, include_all=True))
    )
    return would_script and not would_autogen


def has_event_rules(doc: Any) -> bool:
    """Du an co it nhat 1 luat su kien khong code (__SETTINGS__.eventRules) dang bat."""
    if doc is None:
        return False
    settings = getattr(doc, "settings", None)
    if settings is None:
        return False
    raw = _get_settings_str(settings, ATTR_EVENT_RULES, "")
    if not raw:
        return False
    from model.event_rules import parse_event_rules

    ruleset = parse_event_rules(raw)
    return any(r.enabled for r in ruleset.rules)


def resolve_run_mode(doc: Any) -> str:
    """Quyet dinh che do chay tong the: 'script' | 'interactive' | 'ode'.

    - 'script'      : chay qua PASCLInterpreter (giu nguyen is_script_driven).
    - 'interactive' : khong co PM widget, khong chay script PASCL, nhung co
                      eventRules -> chay vong lap QTimer nhe cho RuleEngine.
    - 'ode'         : chay bo giai ODE Python (RuleEngine van tick kem theo).
    """
    if is_script_driven(doc):
        return RUN_MODE_SCRIPT
    if has_active_data_table(doc):
        return RUN_MODE_ODE
    if not has_pm_widgets(doc) and has_event_rules(doc):
        return RUN_MODE_INTERACTIVE
    return RUN_MODE_ODE

