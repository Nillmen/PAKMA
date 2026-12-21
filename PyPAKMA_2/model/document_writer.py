"""
Ánh xạ từ DocumentWriter.java.
Tuần tự hóa đối tượng Document thành tệp XML định dạng chuẩn của Java JPAKMA (.pap nén GZIP hoặc .pm / .xml thuần).
Bảo lưu đầy đủ thông tin vị trí, công thức, biến, siêu dữ liệu và các chốt bẻ góc via# của đường liên kết mũi tên.
"""
import gzip
import os
import tempfile
from datetime import datetime
from typing import Any
from model.document import Document


class DocumentWriter:
    """
    Trình xuất tệp tài liệu .pap / .pm (Ánh xạ từ DocumentWriter.java).
    Sinh cây XML tuân thủ 100% tài liệu định nghĩa loại dữ liệu (DTD) pakma.dtd của Java JPAKMA.
    """
    @classmethod
    def write_to_file(cls, doc: Document, file_path: str, compress: bool = None, progress=None) -> bool:
        """
        Xuất Document thành tệp dự án.
        Nếu file_path có đuôi .pap hoặc compress=True thì sẽ nén bằng GZIP theo chuẩn gốc JPAKMA.
        progress: tùy chọn LoadProgress/SaveProgress object để báo tiến độ.
        """
        if compress is None:
            compress = file_path.lower().endswith(".pap")

        xml_string = cls.generate_xml(doc, progress=progress)

        # User bấm Cancel trong lúc sinh XML → hủy lưu
        if progress and getattr(progress, 'canceled', False):
            return False

        tmp_path = None
        try:
            target_dir = os.path.dirname(os.path.abspath(file_path)) or "."
            fd, tmp_path = tempfile.mkstemp(
                prefix=".pakma_save_", suffix=".tmp", dir=target_dir
            )
            os.close(fd)
            if compress:
                with gzip.open(tmp_path, "wt", encoding="utf-8") as f:
                    f.write(xml_string)
            else:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    f.write(xml_string)

            os.replace(tmp_path, file_path)
            tmp_path = None
            doc.file_path = file_path
            doc.mark_clean()
            return True
        except Exception as e:
            if tmp_path and os.path.exists(tmp_path):
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            print(f"[DocumentWriter] Error writing file {file_path}: {e}")
            return False

    @classmethod
    def to_string(cls, doc: Document) -> str:
        """Sinh chuỗi XML hoàn chỉnh theo chuẩn pakma-project (alias cho generate_xml)."""
        return cls.generate_xml(doc)

    @classmethod
    def generate_xml(cls, doc: Document, progress=None) -> str:
        """Sinh chuỗi XML hoàn chỉnh theo chuẩn pakma-project."""
        date_str = doc.date or datetime.now().strftime("%d.%m.%Y")
        creator = doc.creator or "PyPAKMA 2"
        title = doc.title or ""
        author = doc.author or ""
        keywords = doc.keywords or ""

        lines = [
            "<?xml version='1.0'?>",
            "<!DOCTYPE pakma-project SYSTEM 'pakma.dtd'>",
            "",
            "<pakma-project>",
            f"  <title>{cls._escape(title)}</title>",
            f"  <creator>{cls._escape(creator)}</creator>",
            f"  <author>{cls._escape(author)}</author>",
            f"  <date>{cls._escape(date_str)}</date>",
            f"  <keywords>{cls._escape(keywords)}</keywords>",
            "  <assoc>",
            "    <name>/</name>",
            "    <items>"
        ]

        # 0. Xuất Cấu hình Mô phỏng & Dự án (__SETTINGS__)
        if hasattr(doc, "settings") and doc.settings:
            lines.extend(cls._format_settings_assoc(doc.settings))

        # 1. Xuất Script nếu có
        if doc.script_content:
            lines.append("      <assoc>")
            lines.append("        <name>__SCRIPT__</name>")
            lines.append("        <items>")
            lines.append("          <string>")
            lines.append("            <key>text</key>")
            lines.append(f"            <value>{cls._escape(doc.script_content)}</value>")
            lines.append("          </string>")
            lines.append("        </items>")
            lines.append("      </assoc>")

        # 2. Xuất các Node vật lý (Model widgets)
        for name, wm in doc.model.widgets.items():
            lines.extend(cls._format_widget_assoc(wm))
            if progress and progress.tick():
                return ""

        # 3. Xuất các đường liên kết mũi tên (ConnectionWidget) kèm chốt via#
        for idx, conn_data in enumerate(doc.connections_data):
            conn_name = conn_data.get("name") or f"ConnectionWidget{idx + 1}"
            lines.extend(cls._format_connection_assoc(conn_name, conn_data))
            if progress and progress.tick():
                return ""

        # 4. Xuất các đối tượng Hoạt họa Animation (nếu có)
        for anim in doc.animation_elements:
            anim_name = anim.get("name", "AnimWidget")
            lines.extend(cls._format_generic_assoc(anim_name, anim))
            if progress and progress.tick():
                return ""

        # Kết thúc assoc gốc
        lines.append("    </items>")
        lines.append("  </assoc>")
        lines.append("</pakma-project>")
        lines.append("")

        return "\n".join(lines)

    @classmethod
    def _format_widget_assoc(cls, wm) -> list[str]:
        """Định dạng một Node mô hình vật lý thành khối thẻ XML <assoc>."""
        lines = [
            "      <assoc>",
            f"        <name>{cls._escape(wm.name)}</name>",
            "        <items>"
        ]

        # Các thuộc tính định danh cơ bản
        cls_name = wm.widget_type
        if not cls_name.startswith("de.uniwuerzburg."):
            cls_name = f"de.uniwuerzburg.physik.pakma.gui.widget.{cls_name}" if cls_name else "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget"

        cls._add_tag(lines, "string", "__CLASS__", cls_name)
        cls._add_tag(lines, "string", "__PID__", "PM")
        cls._add_tag(lines, "string", "__NAME__", wm.display_name)
        cls._add_tag(lines, "integer", "x", int(round(wm.x)))
        cls._add_tag(lines, "integer", "y", int(round(wm.y)))
        cls._add_tag(lines, "integer", "width", int(round(wm.width)))
        cls._add_tag(lines, "integer", "height", int(round(wm.height)))

        if wm.expression:
            cls._add_tag(lines, "string", "formula", wm.expression)
        elif wm.get("formula"):
            cls._add_tag(lines, "string", "formula", str(wm.get("formula")))

        if wm.value is not None and wm.value != 0:
            cls._add_tag(lines, "double", "val", float(wm.value))
        elif wm.get("val") is not None:
            try:
                cls._add_tag(lines, "double", "val", float(wm.get("val")))
            except (ValueError, TypeError):
                pass
        elif wm.value is not None:
            cls._add_tag(lines, "double", "val", float(wm.value))

        if wm.comment:
            cls._add_tag(lines, "string", "description", wm.comment)
        elif wm.get("description"):
            cls._add_tag(lines, "string", "description", str(wm.get("description")))

        # Ghi thuộc tính vị trí nhãn tên di động (label_pos) và nhãn tương thích Java JPAKMA
        label_pos = wm.get("label_pos")
        if label_pos and isinstance(label_pos, (tuple, list)) and len(label_pos) >= 2:
            cls._add_point_tag(lines, "label_pos", float(label_pos[0]), float(label_pos[1]))
            if float(label_pos[1]) < 0:
                cls._add_tag(lines, "string", "toplabel", wm.name)
            else:
                cls._add_tag(lines, "string", "bottomlabel", wm.name)

        # Thêm các thuộc tính mở rộng từ data dictionary
        for k, v in getattr(wm, "data", {}).items():
            if k in ("name", "__NAME__", "x", "y", "width", "height", "formula", "expression", "val", "value", "__CLASS__", "__PID__", "label_pos", "toplabel", "bottomlabel"):
                continue
            cls._add_generic_tag(lines, k, v)

        lines.append("        </items>")
        lines.append("      </assoc>")
        return lines

    @classmethod
    def _format_connection_assoc(cls, conn_name: str, data: dict[str, Any]) -> list[str]:
        """Định dạng một đường liên kết ConnectionWidget kèm các chốt via#."""
        lines = [
            "      <assoc>",
            f"        <name>{cls._escape(conn_name)}</name>",
            "        <items>"
        ]

        cls._add_tag(lines, "string", "__CLASS__", "de.uniwuerzburg.physik.pakma.gui.widget.ConnectionWidget")
        cls._add_tag(lines, "string", "__PID__", "PM")

        if "from" in data:
            cls._add_tag(lines, "string", "from", str(data["from"]))
        if "to" in data:
            cls._add_tag(lines, "string", "to", str(data["to"]))

        via_count = data.get("via#count", 0)
        if via_count > 0:
            cls._add_tag(lines, "integer", "via#count", int(via_count))
            for i in range(via_count):
                key = f"via#{i}"
                if key in data:
                    pt = data[key]
                    if isinstance(pt, (tuple, list)) and len(pt) >= 2:
                        cls._add_point_tag(lines, key, float(pt[0]), float(pt[1]))

        # Các thuộc tính màu sắc và zorder nếu có
        if "color" in data:
            cls._add_tag(lines, "color", "color", data["color"])
        else:
            cls._add_tag(lines, "color", "color", -16777216)  # Đen mặc định

        lines.append("        </items>")
        lines.append("      </assoc>")
        return lines

    @classmethod
    def _format_settings_assoc(cls, settings) -> list[str]:
        """Định dạng đối tượng SettingsModel (__SETTINGS__) thành khối thẻ XML <assoc>."""
        lines = [
            "      <assoc>",
            "        <name>__SETTINGS__</name>",
            "        <items>"
        ]
        all_props: dict[str, Any] = {}
        if hasattr(settings, "properties"):
            all_props.update(settings.properties)
        if hasattr(settings, "data"):
            all_props.update(settings.data)

        # Thứ tự các trường ưu tiên xuất ra khớp với JPAKMA
        order_keys = [
            "coreProgramOption", "coreTimeStep", "coreStartTime", "coreEndTime",
            "coreTimeSpeedUp", "corePseudoOption", "coreStepsOption", "coreSteps",
            "coreBreakOption", "coreBreakCondition", "implicitVariable", "stampStep",
            "stampClear", "autoScript", "autoRun", "setupScript", "updateScript",
            "tidyupScript", "subsScript", "canvasSize", "frameSize", "restoreFrameSize",
            "loopMode", "modelInAnimation"
        ]

        written_keys = set()
        for key in order_keys:
            if key in all_props:
                val = all_props[key]
                written_keys.add(key)
                cls._add_generic_tag(lines, key, val)

        for key, val in all_props.items():
            if key not in written_keys and key not in ("name", "__NAME__", "__CLASS__", "__PID__"):
                cls._add_generic_tag(lines, key, val)

        lines.append("        </items>")
        lines.append("      </assoc>")
        return lines

    @classmethod
    def _format_generic_assoc(cls, name: str, data: dict[str, Any]) -> list[str]:
        """Định dạng đối tượng generic thành khối thẻ XML <assoc>."""
        lines = [
            "      <assoc>",
            f"        <name>{cls._escape(name)}</name>",
            "        <items>"
        ]
        for k, v in data.items():
            if k == "name":
                continue
            cls._add_generic_tag(lines, k, v)
        lines.append("        </items>")
        lines.append("      </assoc>")
        return lines

    @classmethod
    def _add_generic_tag(cls, lines: list[str], key: str, val: Any):
        if isinstance(val, (tuple, list)) and len(val) == 2 and isinstance(val[0], (int, float)) and isinstance(val[1], (int, float)):
            cls._add_point_tag(lines, key, float(val[0]), float(val[1]))
        elif hasattr(val, "rgba"):
            # QColor object
            rgba = val.rgba()
            signed_int = rgba if rgba < 0x80000000 else rgba - 0x100000000
            cls._add_tag(lines, "color", key, signed_int)
        elif isinstance(val, bool):
            cls._add_tag(lines, "integer", key, 1 if val else 0)
        elif isinstance(val, int):
            k_lower = key.lower()
            if "color" in k_lower or k_lower in ("bgcolor", "bordercolor", "fillcolor") or k_lower.startswith("col[") or k_lower.startswith("color"):
                cls._add_tag(lines, "color", key, val)
            else:
                cls._add_tag(lines, "integer", key, val)
        elif isinstance(val, float):
            cls._add_tag(lines, "double", key, val)
        elif isinstance(val, str):
            cls._add_tag(lines, "string", key, val)
        elif isinstance(val, (list, tuple)):
            lines.append("          <vector>")
            lines.append(f"            <key>{cls._escape(key)}</key>")
            lines.append(f"            <size>{len(val)}</size>")
            for item in val:
                lines.append("            <string>")
                lines.append(f"              <value>{cls._escape(str(item))}</value>")
                lines.append("            </string>")
            lines.append("          </vector>")
        else:
            cls._add_tag(lines, "string", key, str(val))

    @classmethod
    def _add_tag(cls, lines: list[str], tag: str, key: str, value: Any):
        lines.append(f"          <{tag}>")
        lines.append(f"            <key>{cls._escape(key)}</key>")
        lines.append(f"            <value>{cls._escape(str(value))}</value>")
        lines.append(f"          </{tag}>")

    @classmethod
    def _add_point_tag(cls, lines: list[str], key: str, x: float, y: float):
        lines.append("          <point>")
        lines.append(f"            <key>{cls._escape(key)}</key>")
        lines.append(f"            <x>{x}</x>")
        lines.append(f"            <y>{y}</y>")
        lines.append("          </point>")

    @staticmethod
    def _escape(text: str) -> str:
        """Escape các ký tự đặc biệt theo chuẩn XML."""
        if text is None:
            return ""
        return (
            str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&apos;")
        )
