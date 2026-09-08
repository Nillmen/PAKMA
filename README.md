# PAKMA Workspace (Java to Python Physics Simulation)

Không gian làm việc tổng thể cho dự án tái cấu trúc phần mềm mô phỏng vật lý **JPAKMA** (*Physikalisches Praktikum Modellierung und Animation* - Đại học Würzburg, CHLB Đức) sang nền tảng Python hiện đại (**PyPAKMA_2**).

> 🔒 **DỰ ÁN NGHIÊN CỨU NỘI BỘ (PRIVATE WORKSPACE)**

---

## 📂 Cấu trúc Workspace

```
PAKMA/
├── KeHoach_XayDung_Python_JPAKMA.txt   # Bộ não định hướng: Lộ trình 6 giai đoạn, nguyên tắc và nhật ký
├── .gitignore                          # Cấu hình bỏ qua file rác (Python cache, Maven class...)
├── README.md                           # Hướng dẫn tổng quan không gian làm việc
│
├── JPAKMA/                             # MÃ NGUỒN JAVA GỐC (Dùng để đối chiếu 1:1)
│   ├── pom.xml                         # Cấu hình Maven build
│   ├── target/jpakma-1.0-SNAPSHOT.jar  # Bản build độc lập chạy ngay bằng Java
│   ├── de/uniwuerzburg/...             # Toàn bộ mã nguồn Java Swing gốc
│   ├── images/                         # Bộ icon gốc
│   └── ...
│
└── PyPAKMA_2/                          # DỰ ÁN PYTHON CHÍNH (ĐANG PHÁT TRIỂN)
    ├── main.py                         # File thực thi chính
    ├── requirements.txt                # Thư viện phụ thuộc (PyQt6, pyqtgraph, numpy...)
    ├── README.md                       # Tài liệu chi tiết của phiên bản Python
    ├── gui/                            # Giao diện người dùng thuần code (khớp 1:1 với gui của Java)
    │   ├── dlg/                        # Hệ thống hộp thoại thuộc tính
    │   └── widget/                     # Hệ thống Canvas & Đối tượng đồ họa
    ├── util/                           # Hằng số (constants.py) và nạp tài nguyên
    └── resources/                      # Ảnh và QSS stylesheet
```

---

## 🚀 Hướng dẫn Chạy Nhanh

### 1. Chạy bản Java gốc (để đối chiếu chức năng và giao diện)
```bash
java -jar JPAKMA/target/jpakma-1.0-SNAPSHOT.jar
```

### 2. Chạy bản Python (PyPAKMA_2)
```bash
cd PyPAKMA_2
pip install -r requirements.txt
python main.py
```

---

## 🎯 Quy tắc Làm việc Nhóm
- **Luôn đối chiếu mã nguồn**: Khi viết bất kỳ chức năng hay class mới nào trong `PyPAKMA_2`, hãy mở mã nguồn tương ứng trong `JPAKMA/` để bám sát 100% logic, tên hàm và thuật toán gốc.
- **Cập nhật kế hoạch**: Đọc và ghi log công việc sau mỗi giai đoạn vào [KeHoach_XayDung_Python_JPAKMA.txt](KeHoach_XayDung_Python_JPAKMA.txt).
