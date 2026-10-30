"""Bản dịch cho các chuỗi do Qt tự vẽ (menu chuột phải, nút hộp thoại chuẩn...).

PyPAKMA tự dịch chuỗi của mình qua resources/i18n/*.json, nhưng các widget dựng
sẵn của Qt (QLineEdit, QPlainTextEdit, QTextBrowser, QColorDialog, QFontDialog,
QMessageBox, QDialogButtonBox) lại lấy chuỗi từ bộ dịch .qm của Qt. PyQt6 trên
Windows chỉ kèm qtbase_de.qm... chứ không có qtbase_vi.qm, nên khi chọn tiếng Việt
những chỗ đó vẫn hiện tiếng Anh.

QtBuiltinTranslator là QTranslator thuần Python: tra bảng dưới đây thay cho file
.qm. Chuỗi nào chưa có trong bảng thì trả lại nguyên bản tiếng Anh nên không bao
giờ làm hỏng giao diện. Muốn bổ sung chỉ cần thêm một dòng vào bảng.
"""
from PyQt6.QtCore import QTranslator

# Menu chuột phải của mọi widget soạn thảo văn bản (Qt dùng chung một bộ chuỗi).
_MENU_SOAN_THAO = {
    "&Undo": "&Hoàn tác",
    "&Redo": "&Làm lại",
    "Cu&t": "Cắt",
    "&Copy": "&Sao chép",
    "&Paste": "&Dán",
    "Delete": "Xóa",
    "Select All": "Chọn tất cả",
    "Copy &Link Location": "Sao chép &địa chỉ liên kết",
    "Open Link": "Mở liên kết",
    "Insert Unicode control character": "Chèn ký tự điều khiển Unicode",
}

# Nút chuẩn trong hộp thoại (Qt lấy theo QPlatformTheme, không theo từng hộp).
_NUT_CHUAN = {
    "&Save": "&Lưu",
    "Save": "Lưu",
    "&Cancel": "&Hủy",
    "Cancel": "Hủy",
    "Close": "Đóng",
    "&Close": "&Đóng",
    "&Discard": "&Bỏ",
    "Discard": "Bỏ",
    "Don't Save": "Không lưu",
    "&Apply": "&Áp dụng",
    "Apply": "Áp dụng",
    "&Reset": "&Đặt lại",
    "Reset": "Đặt lại",
    "Restore &Defaults": "Khôi phục &mặc định",
    "Restore Defaults": "Khôi phục mặc định",
    "&Help": "&Trợ giúp",
    "Help": "Trợ giúp",
    "OK": "OK",
    "&Yes": "&Có",
    "Yes": "Có",
    "Yes to &All": "Có cho tất &cả",
    "Yes to All": "Có cho tất cả",
    "&No": "&Không",
    "No": "Không",
    "N&o to All": "Không cho tất cả",
    "No to All": "Không cho tất cả",
    "Abort": "Hủy bỏ",
    "Retry": "Thử lại",
    "Ignore": "Bỏ qua",
    "Open": "Mở",
}

_HOP_THOAI_MAU = {
    "&Basic colors": "Màu cơ &bản",
    "&Custom colors": "Màu &tự chọn",
    "&Add to Custom Colors": "Thêm vào màu &tự chọn",
    "&Pick Screen Color": "&Chọn màu trên màn hình",
    "Hu&e:": "Sắc &màu:",
    "&Sat:": "Độ &bão hòa:",
    "&Val:": "Độ &sáng:",
    "&Red:": "&Đỏ:",
    "&Green:": "&Xanh lá:",
    "&Blue:": "&Xanh dương:",
    "Bl&ue:": "&Xanh dương:",
    "A&lpha channel:": "Kênh &alpha:",
    "&HTML:": "&HTML:",
    "&Name:": "&Tên:",
    "Select Color": "Chọn màu",
}

_HOP_THOAI_PHONG = {
    "&Font": "&Phông chữ",
    "&Font:": "&Phông chữ:",
    "Font st&yle": "&Kiểu chữ",
    "Font st&yle:": "&Kiểu chữ:",
    "&Size": "Cỡ &chữ",
    "&Size:": "Cỡ &chữ:",
    "Effects": "Hiệu ứng",
    "Stri&keout": "Gạch &ngang",
    "&Underline": "&Gạch chân",
    "Sample": "Mẫu",
    "Scr&ipt": "Bảng &mã",
    "Scr&ipt:": "Bảng &mã:",
    "&Writing System": "&Hệ chữ viết",
    "Wr&iting System": "&Hệ chữ viết",
    "Select Font": "Chọn phông chữ",
}

# Tên hệ chữ viết trong danh sách của hộp thoại phông chữ (QFontDatabase).
_HE_CHU_VIET = {
    "Any": "Mọi hệ chữ",
    "Arabic": "Ả Rập",
    "Armenian": "Armenia",
    "Bengali": "Bengal",
    "Cyrillic": "Kirin",
    "Georgian": "Gruzia",
    "Greek": "Hy Lạp",
    "Hebrew": "Do Thái",
    "Italic": "Nghiêng",
    "Japanese": "Nhật Bản",
    "Khmer": "Khmer",
    "Korean": "Hàn Quốc",
    "Lao": "Lào",
    "Latin": "Latinh",
    "Myanmar": "Myanmar",
    "Normal": "Thường",
    "Oblique": "Xiên",
    "Runic": "Rune",
    "Simplified Chinese": "Trung giản thể",
    "Sinhala": "Sinhala",
    "Symbol": "Ký hiệu",
    "Syriac": "Syriac",
    "Thai": "Thái",
    "Tibetan": "Tây Tạng",
    "Traditional Chinese": "Trung phồn thể",
    "Vietnamese": "Tiếng Việt",
}

_HOP_THOAI_THONG_BAO = {
    "Show Details...": "Hiện chi tiết...",
    "Hide Details...": "Ẩn chi tiết...",
    "Show &Details...": "Hiện &chi tiết...",
    "Hide &Details...": "Ẩn &chi tiết...",
}

_HOP_THOAI_NHAP = {
    "&OK": "&OK",
    "OK": "OK",
}

# Bảng dịch theo mã ngôn ngữ. Ngôn ngữ nào có .qm của Qt thì dùng .qm (xem
# util/i18n.py::_apply_qt_translator), bảng ở đây chỉ là phương án thay thế.
VI = {
    "QPlatformTheme": _NUT_CHUAN,
    "QMessageBox": _HOP_THOAI_THONG_BAO,
    "QDialogButtonBox": _NUT_CHUAN,
    "QInputDialog": _HOP_THOAI_NHAP,
    "QLineEdit": _MENU_SOAN_THAO,
    "QWidgetTextControl": _MENU_SOAN_THAO,
    "QTextEdit": _MENU_SOAN_THAO,
    "QPlainTextEdit": _MENU_SOAN_THAO,
    "QTextBrowser": _MENU_SOAN_THAO,
    "QColorDialog": _HOP_THOAI_MAU,
    "QFontDialog": _HOP_THOAI_PHONG,
    "QFontDatabase": _HE_CHU_VIET,
    "QAbstractSpinBox": {
        "&Step up": "Tăng một &bậc",
        "Step &down": "Giảm một &bậc",
    },
}

QT_BUILTIN_TABLES = {
    "vi": VI,
}


class QtBuiltinTranslator(QTranslator):
    """QTranslator tra bảng Python thay cho file .qm của Qt."""

    def __init__(self, table: dict, parent=None):
        super().__init__(parent)
        self._table = table

    def translate(self, context, source_text, disambiguation=None, n=-1):
        entry = self._table.get(context)
        if not entry:
            return source_text
        # Chuỗi lạ: trả lại nguyên bản. KHÔNG được trả "" - Qt coi chuỗi rỗng là
        # bản dịch hợp lệ và sẽ hiển thị ô trống mất chữ.
        return entry.get(source_text, source_text)
