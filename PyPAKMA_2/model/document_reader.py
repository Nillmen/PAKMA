"""
Ánh xạ từ DocumentReader.java.
Phân tích cú pháp tệp XML (.pap nén GZIP hoặc .pm / .xml thuần) của dự án JPAKMA gốc.
Nạp đầy đủ dữ liệu Model, Script, Animation, và các liên kết ConnectionWidget kèm chốt bẻ góc via#.
"""
import gzip
import xml.etree.ElementTree as ET
from typing import Any
from model.document import Document
from model.widget_model import WidgetModel


class DocumentReader:
    """
    Trình đọc tệp dự án .pap / .pm (Ánh xạ từ DocumentReader.java).
    Tương thích 100% với đặc tả cây thẻ XML pakma-project của Java JPAKMA.
    """
    @classmethod
    def read_from_file(cls, file_path: str) -> Document:
        """Đọc và khởi tạo đối tượng Document từ tệp .pap (GZIP) hoặc tệp XML (.pm)."""
        doc = Document(file_path=file_path)
        content = cls._load_file_content(file_path)
        if not content:
            return doc

        try:
            root = ET.fromstring(content)
            with doc.transaction():
                cls._parse_document(root, doc)
            doc.mark_clean()
        except Exception as e:
            print(f"[DocumentReader] Error parsing XML from {file_path}: {e}")

        return doc

    @classmethod
    def read_from_string(cls, content: str) -> Document:
        """Đọc và khởi tạo đối tượng Document trực tiếp từ chuỗi XML."""
        doc = Document()
        if not content:
            return doc
        try:
            root = ET.fromstring(content)
            with doc.transaction():
                cls._parse_document(root, doc)
            doc.mark_clean()
        except Exception as e:
            print(f"[DocumentReader] Error parsing XML from string: {e}")
        return doc

    @staticmethod
    def _load_file_content(file_path: str) -> str:
        """Đọc nội dung văn bản từ tệp, tự động phát hiện và giải nén GZIP nếu cần."""
        # Thử đọc dạng GZIP trước (.pap)
        try:
            with gzip.open(file_path, "rt", encoding="utf-8") as f:
                return f.read()
        except Exception:
            pass

        try:
            with gzip.open(file_path, "rt", encoding="iso-8859-1") as f:
                return f.read()
        except Exception:
            pass

        # Đọc dạng file văn bản thông thường (.pm / .xml)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            try:
                with open(file_path, "r", encoding="iso-8859-1") as f:
                    return f.read()
            except Exception as e:
                print(f"[DocumentReader] Failed to read {file_path}: {e}")
                return ""

    @classmethod
    def _parse_document(cls, root: ET.Element, doc: Document):
        """Phân tích các nhánh thẻ của tệp pakma-project."""
        # Đọc siêu dữ liệu (metadata)
        for tag in ("title", "author", "creator", "date", "keywords"):
            elem = root.find(tag)
            if elem is not None and elem.text:
                setattr(doc, tag, elem.text.strip())

        # Tìm các assoc bên dưới <assoc><name>/</name><items>
        # Hoặc tìm trực tiếp các assoc cấp 2
        assoc_items = root.findall("./assoc/items/assoc")
        if not assoc_items:
            assoc_items = root.findall(".//assoc")

        for item in assoc_items:
            name_elem = item.find("name")
            name = name_elem.text.strip() if name_elem is not None and name_elem.text else ""
            if not name or name == "/":
                continue

            parsed_data = cls._parse_assoc_items(item)
            parsed_data["name"] = name

            # Tạo WidgetModel đại diện
            wm = WidgetModel(name=name)
            for k, v in parsed_data.items():
                wm.put(k, v)

            doc.raw_widgets.append(parsed_data)

            pid = parsed_data.get("__PID__", "")
            cls_name = parsed_data.get("__CLASS__", "") or parsed_data.get("className", "")

            # Phân loại theo mục đích sử dụng
            if name == "__SETTINGS__":
                # Thiết lập mô phỏng và cấu hình dự án (__SETTINGS__)
                for k, v in parsed_data.items():
                    if k != "name":
                        doc.settings.put(k, v)

            elif name == "__SCRIPT__" or "text" in parsed_data and pid == "":
                # Script code tab
                script_text = parsed_data.get("text", "")
                if script_text:
                    doc.script_content = script_text

            elif pid == "PM":
                # Tab Model vật lý
                if "ConnectionWidget" in cls_name:
                    doc.connections_data.append(parsed_data)
                    from_val = parsed_data.get("from", "")
                    to_val = parsed_data.get("to", "")
                    src_name = from_val.split("@")[0] if "@" in from_val else from_val
                    dst_name = to_val.split("@")[0] if "@" in to_val else to_val
                    if src_name and dst_name:
                        doc.model.add_connection(src_name, dst_name)
                else:
                    doc.model.add_widget(wm)

            elif pid == "GR":
                # Tab Hoạt họa Animation
                if cls_name:
                    doc.animation_elements.append(parsed_data)
                else:
                    doc.metadata_items[name] = parsed_data

            else:
                # Nếu không có PID cụ thể, kiểm tra tên lớp
                if "ConnectionWidget" in cls_name:
                    doc.connections_data.append(parsed_data)
                elif "PM" in cls_name:
                    doc.model.add_widget(wm)
                elif cls_name:
                    doc.animation_elements.append(parsed_data)
                else:
                    doc.metadata_items[name] = parsed_data

        cls._extract_groups(doc)

    @staticmethod
    def _extract_groups(doc: Document):
        """Trích xuất các nhóm đối tượng JPAKMA (`groups` + `group0`, `group1`, ...) vào `doc.groups`."""
        groups_meta = doc.metadata_items.get("groups")
        if not isinstance(groups_meta, dict):
            return
        skip_keys = {"name", "__NAME__", "hidden", "locked", "__PID__", "__CLASS__"}
        indexed: list[tuple[int, str]] = []
        extra: list[str] = []
        for k, v in groups_meta.items():
            if k in skip_keys or not isinstance(v, str) or not v.strip():
                continue
            gid = v.strip()
            try:
                indexed.append((int(k), gid))
            except (TypeError, ValueError):
                extra.append(gid)
        indexed.sort(key=lambda pair: pair[0])
        ordered_ids = [gid for _, gid in indexed] + extra

        first_group_for: dict[str, str] = {}
        for gid in ordered_ids:
            grp_data = doc.metadata_items.get(gid)
            if not isinstance(grp_data, dict):
                continue
            display_name = str(grp_data.get("__NAME__") or gid).strip() or gid
            try:
                hidden = bool(int(grp_data.get("hidden", 0) or 0))
            except (TypeError, ValueError):
                hidden = False
            members = [
                str(k).strip()
                for k in grp_data.keys()
                if k not in skip_keys and str(k).strip()
            ]
            doc.groups[gid] = {
                "name": display_name,
                "members": members,
                "hidden": hidden,
            }
            for m in members:
                first_group_for.setdefault(m, gid)

        # Gán nhóm đầu tiên cho widget chưa có khóa `group` để GroupFrame hiển thị được.
        if first_group_for:
            for elem in doc.animation_elements:
                if isinstance(elem, dict) and not elem.get("group"):
                    nm = elem.get("name")
                    if nm in first_group_for:
                        elem["group"] = first_group_for[nm]

    @staticmethod
    def _parse_assoc_items(assoc_elem: ET.Element) -> dict[str, Any]:
        """Phân tích các cặp kiểu dữ liệu và thuộc tính bên trong <items> của một assoc."""
        data: dict[str, Any] = {}
        items_elem = assoc_elem.find("items")
        if items_elem is None:
            return data

        for child in items_elem:
            key_elem = child.find("key")
            if key_elem is None or not key_elem.text:
                continue
            key = key_elem.text.strip()
            tag = child.tag.lower()

            if tag == "point":
                x_elem = child.find("x")
                y_elem = child.find("y")
                x = float(x_elem.text.strip()) if x_elem is not None and x_elem.text else 0.0
                y = float(y_elem.text.strip()) if y_elem is not None and y_elem.text else 0.0
                data[key] = (x, y)

            elif tag in ("integer", "int"):
                val_elem = child.find("value")
                try:
                    data[key] = int(val_elem.text.strip()) if val_elem is not None and val_elem.text else 0
                except (ValueError, TypeError):
                    data[key] = 0

            elif tag in ("double", "float"):
                val_elem = child.find("value")
                try:
                    data[key] = float(val_elem.text.strip()) if val_elem is not None and val_elem.text else 0.0
                except (ValueError, TypeError):
                    data[key] = 0.0

            elif tag == "string":
                val_elem = child.find("value")
                data[key] = val_elem.text if val_elem is not None and val_elem.text is not None else ""

            elif tag == "color":
                val_elem = child.find("value")
                try:
                    data[key] = int(val_elem.text.strip()) if val_elem is not None and val_elem.text else 0
                except (ValueError, TypeError):
                    data[key] = 0

            elif tag == "vector":
                # Danh sách phần tử
                sub_items = []
                for sub in child:
                    if sub.tag != "key" and sub.tag != "size":
                        v_elem = sub.find("value")
                        if v_elem is not None and v_elem.text:
                            sub_items.append(v_elem.text)
                data[key] = sub_items

            else:
                val_elem = child.find("value")
                data[key] = val_elem.text if val_elem is not None and val_elem.text else ""

        return data
