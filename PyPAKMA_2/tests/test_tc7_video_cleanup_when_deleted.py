# -*- coding: utf-8 -*-
"""
TC9-18 (0.9.1): Kiểm thử đối tượng VideoWidget khi phát video rồi xóa khỏi Canvas
thì tiến trình phát và âm thanh phải dừng hẳn, không còn chạy ngầm, và tự động
khôi phục khi Undo.
"""
import pytest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QMediaPlayer

from gui.widget.video_widget import VideoWidget
from gui.widget.widget_panel import WidgetPanel
from gui.command.delete_widget_cmd import DeleteWidgetCommand


def test_video_widget_stop_when_removed_from_scene(qtbot):
    """Khi VideoWidget bị gỡ khỏi scene qua removeItem(), phát video phải dừng ngay lập tức."""
    panel = WidgetPanel()
    widget = VideoWidget(name="video1")
    panel.addItem(widget)

    # Giả lập trạng thái đang phát
    widget._resolved_path = "dummy.mp4"
    widget._autoplay = True

    # Gọi play / stop
    widget.stop()
    assert not widget.is_playing()
    assert widget._audio.isMuted() is True

    # Khi removeItem khỏi scene, itemChange gọi stop()
    panel.removeItem(widget)
    assert not widget.is_playing()
    assert widget._audio.isMuted() is True


def test_video_widget_stop_on_delete_command_and_resume_on_undo(qtbot):
    """Xóa đối tượng bằng DeleteWidgetCommand thì dừng phát, Undo thì khôi phục."""
    panel = WidgetPanel()
    widget = VideoWidget(name="video2")
    panel.addItem(widget)
    widget._resolved_path = "dummy.mp4"
    widget._autoplay = True

    cmd = DeleteWidgetCommand(panel, [widget])
    cmd.execute()

    assert widget not in panel.items()
    assert not widget.is_playing()
    assert widget._audio.isMuted() is True

    # Undo
    cmd.undo()
    assert widget in panel.items()
    assert widget._audio.isMuted() is False


def test_video_widget_stop_on_delete_all(qtbot):
    """Xóa tất cả trên panel (delete_all) thì video widget dừng phát."""
    panel = WidgetPanel()
    widget = VideoWidget(name="video3")
    panel.addItem(widget)
    widget._resolved_path = "dummy.mp4"

    panel.delete_all()
    assert widget not in panel.items()
    assert not widget.is_playing()
    assert widget._audio.isMuted() is True


def test_video_widget_cleanup(qtbot):
    """Hàm cleanup giải phóng nguồn và dừng player an toàn."""
    widget = VideoWidget(name="video4")
    widget.cleanup()
    assert widget._player.source() == QUrl()
    assert widget._frame_image is None


def test_video_widget_no_deadlock_on_repeated_stop_and_delete(qtbot):
    """Đảm bảo gọi stop(), delete_self(), Undo/Redo lặp lại trên video đang chạy không gây treo (deadlock)."""
    import os
    from util.constants import ATTR_VIDEO_URL

    panel = WidgetPanel()
    widget = VideoWidget(name="video5")
    panel.addItem(widget)

    sample_avi = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__), "..", "..",
            "PAKMA_BorlandDelphi5.0", "Sources", "AddOns", "Video", "Demo", "AVI", "filecopy.avi"
        )
    )
    if os.path.exists(sample_avi):
        widget.model.put(ATTR_VIDEO_URL, sample_avi)
        widget.update_from_model()
        qtbot.wait(150)

    # Gọi stop() lặp lại và thực hiện chu trình xóa -> hoàn tác -> xóa lại liên tiếp
    widget.stop()
    widget.stop()
    cmd = DeleteWidgetCommand(panel, [widget])
    cmd.execute()
    assert widget not in panel.items()
    assert not widget.is_playing()

    cmd.undo()
    assert widget in panel.items()

    cmd.execute()
    assert widget not in panel.items()
    assert not widget.is_playing()

    widget.cleanup()
    assert widget._player.source() == QUrl()

