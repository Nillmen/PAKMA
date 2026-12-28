# -*- coding: utf-8 -*-
"""Cấu hình pytest cho PyPAKMA_2: chạy headless (offscreen) + đường dẫn import
+ mấy đồ giả dùng chung cho các test hộp thoại thuộc tính."""
import os
import sys
import pathlib

# Qt offscreen trước khi bất kỳ import PyQt6 nào xảy ra (môi trường CI/máy không
# có display vẫn chạy được test GUI).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# Máy có cả PySide6 lẫn PyQt6: pytest-qt mặc định ưu tiên PySide6 → ép về
# PyQt6 (binding thật của dự án) qua PYTEST_QT_API để isinstance(QWidget) khớp.
os.environ.setdefault("PYTEST_QT_API", "pyqt6")

# Font thật của Windows: offscreen không tự tìm thấy font hệ thống.
_WIN_FONTS = "C:/Windows/Fonts"
if os.path.isdir(_WIN_FONTS):
    os.environ.setdefault("QT_QPA_FONTDIR", _WIN_FONTS)

# Đảm bảo thư mục gốc dự án (chứa gui/, util/, model/) nằm trên sys.path
# để "import gui.dlg..." hoạt động khi pytest thu test từ tests/.
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pytest                                        # noqa: E402
from PyQt6.QtCore import QSettings                    # noqa: E402
from PyQt6.QtWidgets import QGraphicsScene, QWidget   # noqa: E402

from model.widget_model import WidgetModel            # noqa: E402
from util.i18n import I18nManager                     # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _ngon_ngu_tieng_anh():
    """Cố định ngôn ngữ tiếng Anh cho cả phiên test.

    Từ 0.7.6 ngôn ngữ được nhớ trong QSettings, nên máy đang để tiếng Đức sẽ
    làm hỏng các test so sánh chuỗi tiếng Anh. Gỡ lựa chọn đã lưu, chạy test
    bằng tiếng Anh rồi trả lại giá trị cũ khi xong.
    """
    settings = QSettings("PAKMA", "PyPAKMA_2")
    da_luu = settings.value("language")
    settings.remove("language")
    I18nManager.get_instance().set_language("en")
    yield
    try:
        s = QSettings("PAKMA", "PyPAKMA_2")
        if da_luu in (None, ""):
            s.remove("language")
        else:
            s.setValue("language", da_luu)
    except Exception:
        pass


@pytest.fixture(autouse=True)
def _qapp(qapp):
    """Mọi test deu co QApplication: sheet/owner la QWidget that."""
    return qapp


@pytest.fixture(autouse=True)
def _cleanup_script_contexts():
    """Dung moi ScriptContext/QTimer va luong nen tao trong test de tranh access violation trong QEventLoop.exec() tren Windows CI."""
    import weakref
    from pme.script.script_context import ScriptContext

    live_ctxs = weakref.WeakSet()
    orig_init = ScriptContext.__init__

    def _tracked_init(self, *args, **kwargs):
        orig_init(self, *args, **kwargs)
        live_ctxs.add(self)

    ScriptContext.__init__ = _tracked_init
    try:
        yield
    finally:
        ScriptContext.__init__ = orig_init
        for ctx in list(live_ctxs):
            try:
                ctx.stop()
            except Exception:
                pass


class FakeOwner(QWidget):
    """Owner toi thieu cua PropertyDialogSheet: `model`, `widget`, `scene`.

    Mac dinh `model` lay cua widget (ung xu nhu that); truyen model vao khi
    test can mot model gia co san thuoc tinh.
    """

    def __init__(self, model=None, widget=None):
        super().__init__()
        self.widget = widget
        if model is None:
            model = getattr(widget, "model", None) or WidgetModel("owner")
        self.model = model
        # `widget` co the la vat gia toi thieu (khong phai Widget that) -> chi
        # lay scene khi no co that.
        get_scene = getattr(widget, "scene", None)
        self.scene = get_scene() if callable(get_scene) else None


# Scene bi thu don se xoa luon vat ben trong -> giu tham chieu ca session.
_KEPT_SCENES = []


def put_on_scene(*widgets):
    """Dat widget len Scene.

    Widget cua PyPAKMA la QGraphicsItem (khong phai QWidget) nen khong the dua
    vao `qtbot.addWidget`; phai co Scene moi song du cho paint/simulation.
    """
    scene = QGraphicsScene()
    for widget in widgets:
        scene.addItem(widget)
    _KEPT_SCENES.append(scene)
    return scene
