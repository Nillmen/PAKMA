"""
Anh xa tu cua so tro giup JPAKMA (help/ + Action "Help").

Hop thoai tro giup nhe: huong dan su dung ngan + thong tin ve (About). Toan bo
chuoi qua tr() de i18n (en/vi/de). Cong nguyen `help/` cua JPAKMA de trong,
khong bat buoc o phase nay.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTextBrowser, QPushButton,
    QDialogButtonBox, QApplication,
)
from PyQt6.QtCore import Qt

from util.i18n import tr, I18nManager
from util.resource_manager import load_stylesheet
from util.constants import FILE_DIALOG_QSS
from util.app_version import get_app_version_label


APP_VERSION = get_app_version_label()


def _help_html() -> str:
    """Noi dung tro giup (guong huong dan su dung co ban cua JPAKMA)."""
    intro = tr(
        "help.intro",
        "<h2>PyPAKMA</h2>"
        "<p>PyPAKMA is the Python/Qt port of the JPAKMA physics sandbox: "
        "build a pictorial model, attach formulas/differentiation and run "
        "the simulation.</p>")
    steps = tr(
        "help.steps",
        "<h3>Basic steps</h3>"
        "<ol>"
        "<li><b>New / Open</b>: create a new project or open a <code>.pap</code>/<code>.xml</code> file.</li>"
        "<li><b>Model</b>: add widgets (arrows, quantities, graphs...) to the canvas and "
        "declare their properties via the Properties dialog.</li>"
        "<li><b>Project Options</b>: set the time step (dt) and model options.</li>"
        "<li><b>Measle Setup</b>: choose a measurement source (Synthetic needs no hardware, "
        "or LabPro) and view the oscilloscope.</li>"
        "<li><b>Compile / Run</b>: click <b>Run (F9)</b> to simulate the Model directly, or compile custom PASCL scripts (F8) before running.</li>"
        "<li><b>Snapshot</b>: export the visible panel to an SVG (or PNG) file.</li>"
        "<li><b>Save</b>: save the project as <code>.pap</code> (gzipped XML) or <code>.xml</code>.</li>"
        "</ol>")
    tips = tr(
        "help.tips",
        "<h3>Tips</h3>"
        "<ul>"
        "<li>Double-click a widget to open its property dialog (the unified <b>Geometry</b> tab combines P1/P2 points and Formulas).</li>"
        "<li>Type <b>@</b> (<b>@v</b>, <b>@f</b>, <b>@o</b>) in any formula or <i>Null point</i> field to insert variables, functions, or properties across 37 widget types.</li>"
        "<li>In the <b>Model</b> tab, use <b>Import Data...</b> to drive simulations from a CSV/TSV/XLSX table and <b>Values...</b> to inspect/export step values.</li>"
        "<li>Use the <b>Event Board</b> on the Animation toolbar to create interactive rules without writing code.</li>"
        "<li>The <b>Script</b> tab is hidden by default in <b>Settings</b> (and locked read-only); when enabled, use <b>Get current code</b> to switch to manual scripting.</li>"
        "<li>Press <b>Ctrl+S</b> to save quickly, and <b>Ctrl+R</b> to reset the simulation back to design state.</li>"
        "</ul>")
    shortcuts = tr(
        "help.shortcuts",
        "<h3>Keyboard shortcuts</h3>"
        "<p><b>Menus &amp; commands</b></p>"
        "<table cellpadding=\"2\" cellspacing=\"0\">"
        "<tr><td><code>Ctrl+N</code></td><td>New project</td></tr>"
        "<tr><td><code>Ctrl+O</code></td><td>Open project</td></tr>"
        "<tr><td><code>Ctrl+S</code></td><td>Save</td></tr>"
        "<tr><td><code>Ctrl+Shift+S</code></td><td>Save As...</td></tr>"
        "<tr><td><code>Ctrl+P</code></td><td>Print</td></tr>"
        "<tr><td><code>Ctrl+Z</code></td><td>Undo</td></tr>"
        "<tr><td><code>Ctrl+Y</code></td><td>Redo</td></tr>"
        "<tr><td><code>Ctrl+X</code></td><td>Cut</td></tr>"
        "<tr><td><code>Ctrl+C</code></td><td>Copy</td></tr>"
        "<tr><td><code>Ctrl+V</code></td><td>Paste</td></tr>"
        "<tr><td><code>Ctrl+D</code></td><td>Duplicate</td></tr>"
        "<tr><td><code>Ctrl+A</code></td><td>Select all</td></tr>"
        "<tr><td><code>Ctrl+R</code></td><td>Reset simulation</td></tr>"
        "<tr><td><code>Delete</code></td><td>Delete selection</td></tr>"
        "<tr><td><code>F1</code></td><td>Help</td></tr>"
        "<tr><td><code>F8</code></td><td>Compile script</td></tr>"
        "<tr><td><code>F9</code></td><td>Run simulation</td></tr>"
        "<tr><td><code>F10</code></td><td>Replay</td></tr>"
        "<tr><td><code>F11</code></td><td>Step</td></tr>"
        "<tr><td><code>Space</code></td><td>Pause / resume simulation</td></tr>"
        "</table>"
        "<p><b>Canvas</b></p>"
        "<table cellpadding=\"2\" cellspacing=\"0\">"
        "<tr><td><code>Mouse wheel</code></td><td>Zoom in / out</td></tr>"
        "<tr><td><code>Ctrl+0</code></td><td>Reset zoom to 100%</td></tr>"
        "<tr><td><code>Drag on empty area</code></td><td>Pan the workspace</td></tr>"
        "<tr><td><code>Middle-drag</code></td><td>Pan the workspace</td></tr>"
        "<tr><td><code>Shift/Ctrl + drag</code></td><td>Rubber-band select</td></tr>"
        "<tr><td><code>Double-click</code></td><td>Open widget properties</td></tr>"
        "</table>")
    return intro + steps + tips + shortcuts


class HelpDialog(QDialog):
    """Cua so tro giup ve PyPAKMA (anh xa ho tro JPAKMA)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        from gui.util.window_chrome import configure_dialog_window, WINDOW_MODE_COMPACT
        configure_dialog_window(self, mode=WINDOW_MODE_COMPACT, modal=True)

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        self.browser = QTextBrowser(self)
        self.browser.setOpenExternalLinks(False)
        root.addWidget(self.browser, 1)

        row = QHBoxLayout()
        self.btn_user_guide = QPushButton(self)
        self.btn_user_guide.clicked.connect(self._open_user_guide)
        row.addWidget(self.btn_user_guide)

        self.btn_versions = QPushButton(self)
        self.btn_versions.clicked.connect(self._open_versions)
        row.addWidget(self.btn_versions)

        self.btn_about = QPushButton(self)
        self.btn_about.clicked.connect(self._show_about)
        row.addWidget(self.btn_about)
        row.addStretch()

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        self._btn_close = buttons.button(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        buttons.accepted.connect(self.close)
        row.addWidget(buttons)
        root.addLayout(row)

        self.resize(600, 480)

        # Dich toan bo theo ngon ngu hien tai VA tu cap nhat khi hot-switch
        # (register_retranslate_target goi retranslate_ui() ngay lan dau).
        I18nManager.get_instance().register_retranslate_target(self)

    def retranslate_ui(self):
        """Ap dung lai tieu de + noi dung HTML + nhan nut theo ngon ngu hien tai."""
        self.setWindowTitle(tr("help.title", "Help"))
        self.browser.setHtml(_help_html())
        self.btn_user_guide.setText(tr("help.documents", "Documents..."))
        self.btn_versions.setText(tr("help.versions", "Versions..."))
        self.btn_about.setText(tr("help.about", "About..."))
        if getattr(self, "_btn_close", None) is not None:
            self._btn_close.setText(tr("common.close", "Close"))

    def _open_user_guide(self):
        from gui.dlg.help_viewer import DocumentViewerDialog
        DocumentViewerDialog.open_documentation(self)

    def _open_versions(self):
        from gui.dlg.version_dialog import VersionHistoryDialog
        VersionHistoryDialog.open_versions(self)

    def _show_about(self):
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            tr("help.about_title", "About PyPAKMA"),
            f"<b>{APP_VERSION}</b><br>" + tr(
                "help.about_text",
                "PyPAKMA - the Python/Qt port of JPAKMA (the interactive physics"
                " sandbox of Univ. Wuerzburg)."))
