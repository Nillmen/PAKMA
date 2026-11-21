"""
Package util.constants: Tập hợp và tái xuất (re-export) toàn bộ hằng số của PyPAKMA_2.
Được tổ chức thành các module chuyên trách theo từng miền nghiệp vụ:
  - paths: Đường dẫn thư mục, stylesheet, bộ lọc tệp
  - icons: Danh mục tên file icon (Icons class)
  - gui_constants: Kích thước cửa sổ, thanh công cụ, bảng điều khiển dọc, phông chữ soạn thảo, WCC, Group
  - canvas_constants: Kích thước canvas, lưới tọa độ grid, điều khiển zoom/camera
  - widget_constants: Thuộc tính đối tượng cơ sở và khối mô hình PM (Constant, Function, Cumulate...)
  - arrow_constants: Mũi tên liên kết, rubberband, chốt bẻ góc pylon, điểm mút vector
  - shapes_constants: Các hình khối hoạt họa (Rect, Oval, Spring, Vector, Bar, Text, Poly...)
  - gauges_constants: Các đồng hồ đo (Analog, Digit, Thermometer, Pin, Linear, Coord...) và Đồ thị 2D/3D
  - dialog_constants: Nhãn nút bấm, trường nhập liệu, hộp thoại thuộc tính & kiểm tra tính nhất quán
  - location_constants: Chế độ nhập vị trí (Đơn giản / Công thức) và điểm neo theo trục
  - simulation_constants: Động cơ mô phỏng, tham số thời gian, giải thuật vi phân Euler / RK4
  - action_constants: Lệnh Undo/Redo, menu ngữ cảnh, phím tắt thao tác canvas
"""

from util.constants.paths import *
from util.constants.icons import Icons
from util.constants.gui_constants import *
from util.constants.canvas_constants import *
from util.constants.widget_constants import *
from util.constants.arrow_constants import *
from util.constants.shapes_constants import *
from util.constants.gauges_constants import *
from util.constants.dialog_constants import *
from util.constants.location_constants import *
from util.constants.simulation_constants import *
from util.constants.action_constants import *
from util.constants.token_constants import *
from util.constants.reference_constants import *
from util.constants.event_rule_constants import *

