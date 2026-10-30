# -*- coding: utf-8 -*-
"""Kiểm tra tính đầy đủ của các tệp từ điển i18n (không cần khởi động GUI).

Ba tệp resources/i18n/{en,vi,de}.json phải cùng bộ khóa (không thiếu, không thừa,
không rỗng), và mọi khóa viết trực tiếp trong mã (tr("...")) phải có bản dịch.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
I18N_DIR = ROOT / "resources" / "i18n"
LANGS = ("en", "vi", "de")

# tr("key" ...) - chỉ khóa viết trực tiếp; khóa ghép động được bỏ qua.
TR_CALL = re.compile(r"""\btr\(\s*["']([A-Za-z0-9_.\-]+)["']""")

# {ten} do tr(key, **kwargs) thay giá trị vào; thiếu thì mất chữ, thừa thì lỗi.
PLACEHOLDER = re.compile(r"\{([A-Za-z0-9_]+)\}")


def _flatten(data: dict, prefix: str = "") -> dict:
    out = {}
    for key, value in data.items():
        full = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            out.update(_flatten(value, full))
        else:
            out[full] = value
    return out


def _load(lang: str, folder: pathlib.Path = I18N_DIR) -> dict:
    with open(folder / f"{lang}.json", encoding="utf-8") as f:
        return _flatten(json.load(f))


def _code_keys() -> dict:
    """Khóa tr() dùng trong mã nguồn (bỏ qua tests/)."""
    used = {}
    for path in ROOT.rglob("*.py"):
        rel = path.relative_to(ROOT)
        if rel.parts[0] == "tests" or "__pycache__" in rel.parts:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in TR_CALL.finditer(text):
            used.setdefault(match.group(1), set()).add(str(rel))
    return used


def test_ba_ngon_ngu_cung_bo_khoa():
    catalogs = {lang: _load(lang) for lang in LANGS}
    base = set(catalogs["en"])

    for lang in ("vi", "de"):
        keys = set(catalogs[lang])
        thieu = sorted(base - keys)
        thua = sorted(keys - base)
        assert not thieu, f"{lang}.json thiếu khóa: {thieu[:20]}"
        assert not thua, f"{lang}.json có khóa thừa (không có trong en): {thua[:20]}"


def test_khong_co_ban_dich_rong():
    for lang in LANGS:
        rong = sorted(k for k, v in _load(lang).items() if not str(v).strip())
        assert not rong, f"{lang}.json có bản dịch rỗng: {rong[:20]}"


def test_moi_khoa_trong_ma_deu_co_ban_dich():
    catalogs = {lang: _load(lang) for lang in LANGS}
    used = _code_keys()

    for lang in LANGS:
        thieu = sorted(k for k in used if k not in catalogs[lang])
        assert not thieu, (
            f"{lang}.json thiếu khóa đang dùng trong mã: {thieu[:20]}\n"
            + "\n".join(f"  {k}: {sorted(used[k])[:2]}" for k in thieu[:5])
        )


def test_giu_nguyen_placeholder_cua_ban_goc():
    """Bản dịch phải dùng đúng bộ {tham_so} như en, không thiếu không thừa."""
    catalogs = {lang: _load(lang) for lang in LANGS}

    for lang in ("vi", "de"):
        lech = []
        for key, goc in catalogs["en"].items():
            a = set(PLACEHOLDER.findall(str(goc)))
            b = set(PLACEHOLDER.findall(str(catalogs[lang][key])))
            if a != b:
                lech.append(f"{key}: en={sorted(a)} {lang}={sorted(b)}")
        assert not lech, f"{lang}.json lệch placeholder:\n" + "\n".join(lech[:10])


def test_tu_dien_huong_dan_cung_bo_khoa():
    doc_dir = I18N_DIR / "doc"
    if not doc_dir.is_dir():
        return
    base = set(_load("en", doc_dir))
    for lang in ("vi", "de"):
        path = doc_dir / f"{lang}.json"
        if not path.exists():
            continue
        keys = set(_load(lang, doc_dir))
        assert not (base - keys), f"doc/{lang}.json thiếu khóa: {sorted(base - keys)[:20]}"
        assert not (keys - base), f"doc/{lang}.json thừa khóa: {sorted(keys - base)[:20]}"
