"""
Bột tô màu cú pháp PASCL (PasclHighlighter) cho trình so script.

Ly do co: ban JPAKMA (ScriptView.java) cung KHONG to mau - chi dung font
monospace thuan. Day la nang them ngoai pham vi parity, bo vi trinh so script
da co cot so dong (0.8.x) thi to mau tu nhien lam them de doc (Google/VS Code
yeu cau toi thieu nay cho bat ky editor nao).

Tinh nhat nguon tu phan tirung cua PASCL: bang tu khoa KHONG tu dinh nghia o
day ma lay truc tiep tu PASCLScanner.KEYWORDS (pme/script/pascl_scanner.py) -
ngu duy nhat cua ngon ngu. Neu sau nay them tu khoa (vd song ngữ Việt), highlighter
tu dong theo, khong so roi (nguon ben duoi khong ton tai ban sao chep).

Cac lop mau (phan biet theo mau sac, khong dung range enum cua Qt de tranh
tranh chap voi CSS QSS cua toan ung dung):
  - khoi/doi dong nhan xet  // # /* */  -> xam ( nhu ma JPAKMA dung cho comment)
  - chuoi "..." '...'                     -> luc (phan biet voi chu)
  - so (nguyen/thuc/khoa hoc e)             -> hoi
  - doi tuong <WidgetName> / <*>            -> do tuong (nhot cua PASCL)
  - tu khoa (begin/end/if/for...)           -> xanh cua IN DAM
  - ten ham goi <name>(                      -> vang nhat (built-in + subroutine)

Ky thuat QSyntaxHighlighter: rule khong co trang thai (doan 1 dong) dung
regex; rieng khoi nhan xet /* ... */ co the trai qua nhieu dong nen phai
giu "block state" (setCurrentBlockState/previousBlockState) - day la ly do
lop nay bat buoc dung QSyntaxHighlighter chu khong the thay bang regex don.
"""
import re

from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import (
    QColor, QSyntaxHighlighter, QTextCharFormat, QFont
)


def _rx(pattern: str) -> QRegularExpression:
    """Boc regex ve QRegularExpression (PyQt6 da bo QRegExp nen chi mot duong).
    globalMatch()/capturedStart() du dung cho moi vong duyet o duoi."""
    return QRegularExpression(pattern)


from pme.script.pascl_scanner import PASCLScanner
from util.constants import (
    COLOR_PASCL_COMMENT, COLOR_PASCL_STRING, COLOR_PASCL_NUMBER,
    COLOR_PASCL_WIDGET, COLOR_PASCL_KEYWORD, COLOR_PASCL_FUNCTION,
)

# Ma block: dang nam giua khoi nhan xet nhieu dong /* ... */ (QSyntaxHighlighter
# tu goi lai highlightBlock cho moi dong ke tiep cho toi khi gan state = -1).
_STATE_IN_BLOCK_COMMENT = 1


def _fmt(color: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
    f = QTextCharFormat()
    f.setForeground(QColor(color))
    weight = QFont.Weight.Bold if bold else QFont.Weight.Normal
    f.setFontWeight(weight)
    if italic:
        f.setFontItalic(True)
    return f


class PasclHighlighter(QSyntaxHighlighter):
    """To mau PASCL cho document cua mot QPlainTextEdit (tron LineNumbered)."""

    def __init__(self, document):
        super().__init__(document)

        # --- Cac dinh dang mau ---
        self._comment_fmt = _fmt(COLOR_PASCL_COMMENT, italic=True)   # xam
        self._string_fmt = _fmt(COLOR_PASCL_STRING)                  # luc nhat
        self._number_fmt = _fmt(COLOR_PASCL_NUMBER)                  # hoi/cam
        self._widget_fmt = _fmt(COLOR_PASCL_WIDGET, bold=True)       # do tuong
        self._keyword_fmt = _fmt(COLOR_PASCL_KEYWORD, bold=True)     # xanh IN DAM
        self._function_fmt = _fmt(COLOR_PASCL_FUNCTION)              # vang/tim nhat

        # --- Tu khoat: lay tu PASCLScanner.KEYWORDS (ngu duy nhat) ---
        # Sap xep theo chieu dai giam dan de regex uu tien tu dai hon khi co
        # chong lan (khong that thiet voi PASCL nhung phong xa an toan).
        kws = sorted(PASCLScanner.KEYWORDS.keys(), key=len, reverse=True)
        # \b = ranh gioi tu; nhom (?:...) khong bat de giu so nhom it hon.
        self._keyword_rx = _rx(r"\b(?:" + "|".join(re.escape(k) for k in kws) + r")\b")

        # --- Cac rule khong trang thai (chay thu tu tren moi dong) ---
        # Thu tu QUAN TRONG: comment va string phai chay TRUOC de mau cua no
        # (via _ranges) khong bi rule keyword/number che mp len ben trong.
        # Regex so: nguyen/co the dau am, thap phan, va khoa hoc (1e-3, 2.5E+10).
        self._num_rx = _rx(r"\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b")
        # Widget ref: <Ten> hoac <*> - cua PASCL (dung < cho so sanh nen phai
        # gioi han <Word> khong phai moi dau <).
        self._widget_rx = _rx(r"<(?:[A-Za-z_][A-Za-z0-9_]*|\*)>")
        # Ten ham goi: dinh dang ten ngay truoc '(' -> bao trum built-in (sin,
        # format, getValue...) lan subroutine nguoi dung ma khong can danh sach.
        self._func_rx = _rx(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(")

    # ----------------------------------------------------------------- loi nhi

    def highlightBlock(self, text: str):
        """To mot dong (block) van ban. Duoc Qt goi khi document doi.

        Xu ly hai truong hop trang thai cua khoi nhan xet /* ... */:
          (a) Dong BAT DAU ben trong khoi (previousBlockState == IN): tiep tuc
              an doi tu dau dong cho toi khi gap '*/' (hoac het dong).
          (b) Khoi MO va DONG trong cung dong: xu ly nhu phan trang thai thuong.
        """
        in_comment_at_start = (self.previousBlockState() == _STATE_IN_BLOCK_COMMENT)

        # Vi pham chu nhat cua comment/string (chi so bat dau trong dong) de
        # cac rule sau KHONG to de chup len noi dung ben trong chung.
        protected = []  # list[(start, end)]

        # ---- 1. Nhan xet khoi /* ... */ (da dong, can block state) ----
        i = 0
        if in_comment_at_start:
            # Dong tiep cua khoi bat dau tu dau dong.
            close = text.find("*/", 0)
            if close == -1:
                self.setFormat(0, len(text), self._comment_fmt)
                self.setCurrentBlockState(_STATE_IN_BLOCK_COMMENT)
                return  # ca dong la comment -> cac rule khong con nghia
            else:
                self.setFormat(0, close + 2, self._comment_fmt)
                protected.append((0, close + 2))
                i = close + 2
                self.setCurrentBlockState(-1)
        else:
            self.setCurrentBlockState(-1)

        # ---- 2. Quet tuyen tinh con lai: tim comment/string/nhan xet dong ----
        # Dung mot vong lap quet ky tu (khong dung regex cho phan nay) de phan
        # biet dau '/' chia: // (dong) /* (khoi) / (toan tu chia) - dieu ma
        # regex don thuan khong lam duoc ma khong cham vao toan tu chia.
        n = len(text)
        while i < n:
            ch = text[i]
            nxt = text[i + 1] if i + 1 < n else ""
            # 2a. Nhan xet dong: // hoac # -> den het dong.
            if ch == "#" or (ch == "/" and nxt == "/"):
                self.setFormat(i, n - i, self._comment_fmt)
                protected.append((i, n))
                return  # het dong (comment an moi thu con lai)
            # 2b. Mo khoi nhan xet /* ... */
            if ch == "/" and nxt == "*":
                close = text.find("*/", i + 2)
                if close == -1:
                    self.setFormat(i, n - i, self._comment_fmt)
                    self.setCurrentBlockState(_STATE_IN_BLOCK_COMMENT)
                    return
                self.setFormat(i, close + 2 - i, self._comment_fmt)
                protected.append((i, close + 2))
                i = close + 2
                continue
            # 2c. Chuoi "..." hoac '...' (kem xuong dong `\`).
            if ch in ('"', "'"):
                end = self._scan_string(text, i)
                self.setFormat(i, end - i, self._string_fmt)
                protected.append((i, end))
                i = end
                continue
            i += 1

        # ---- 3. Cac rule con lai: keyword / so / widget / ham (bo qua vung
        #         da duoc bao ve o tren) ----
        self._apply_regex_outside(text, self._keyword_rx, self._keyword_fmt, protected)
        self._apply_regex_outside(text, self._num_rx, self._number_fmt, protected)
        self._apply_regex_outside(text, self._widget_rx, self._widget_fmt, protected)
        # Ham: chi to dinh ten (nhom 1), khong to dau '('.
        self._apply_func_names(text, protected)

    # ----------------------------------------------------------------- tro giup

    @staticmethod
    def _scan_string(text: str, start: int) -> int:
        """Tra ve chi so SAU ky tu cuoi cua chuoi bat dau o `start` (quote
        dau/cuoi cung loai). Cuoi dong chua dong quote -> dung cuoi dong (Qt
        se ve phan con lai o dong tiep khong to mau; khop hanh vi scanner)."""
        quote = text[start]
        i = start + 1
        n = len(text)
        while i < n:
            c = text[i]
            if c == "\\" and i + 1 < n:
                i += 2  # bo qua ky tu duoc escape
                continue
            if c == quote:
                return i + 1
            i += 1
        return n

    def _apply_regex_outside(self, text, rx, fmt, protected):
        """Chay regex toan dong nhung bo qua ket qua trung vung protected."""
        it = rx.globalMatch(text)
        while it.hasNext():
            m = it.next()
            s, ln = m.capturedStart(), m.capturedLength()
            if ln > 0 and not self._overlaps(s, s + ln, protected):
                self.setFormat(s, ln, fmt)

    def _apply_func_names(self, text, protected):
        """To rieng ten ham (nhom 1 cua _func_rx), bo dau '(' va vung protected."""
        it = self._func_rx.globalMatch(text)
        while it.hasNext():
            m = it.next()
            s = m.capturedStart(1)
            ln = m.capturedLength(1)
            if s >= 0 and ln > 0 and not self._overlaps(s, s + ln, protected):
                self.setFormat(s, ln, self._function_fmt)

    @staticmethod
    def _overlaps(a0: int, a1: int, ranges) -> bool:
        """True neu doan [a0,a1) trung bat ky vung protected nao."""
        for b0, b1 in ranges:
            if a0 < b1 and b0 < a1:
                return True
        return False
