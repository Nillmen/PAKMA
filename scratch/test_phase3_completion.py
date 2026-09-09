"""
Kiểm thử toàn diện hoàn thiện 100% Giai đoạn 3 (Data & Persistence Layer):
1. SettingsModel: Quản lý cấu hình bài toán mô phỏng (__SETTINGS__)
2. Document Transaction Queue & Query Helpers
3. DocumentReader & DocumentWriter: Round-trip bảo toàn __SETTINGS__ với file demo .pap
4. PMConsistencyDialog: Hộp thoại kiểm tra tính nhất quán mô hình
"""
import sys
import os
import tempfile
from PyQt6.QtWidgets import QApplication

# Đảm bảo đường dẫn import trỏ đến PyPAKMA_2
current_dir = os.path.dirname(os.path.abspath(__file__))
pakma_root = os.path.abspath(os.path.join(current_dir, "..", "PyPAKMA_2"))
if pakma_root not in sys.path:
    sys.path.insert(0, pakma_root)

from model import Document, SettingsModel, WidgetModel, NotificationCenter, DocumentReader, DocumentWriter
from gui.dlg import PMConsistencyDialog


def test_settings_model():
    print("\n--- 1. Testing SettingsModel ---")
    doc = Document()
    s = doc.settings
    assert s.name == "__SETTINGS__", f"Expected __SETTINGS__, got {s.name}"
    assert s.is_rk4 is False, "Default solver should be Euler"
    assert s.solver_type == "Euler"
    assert s.start_time == 0.0
    assert s.end_time == 20.0
    assert s.time_step == 0.1
    assert s.implicit_variable == "t"
    assert s.model_in_animation is False

    # Test modifications
    s.is_rk4 = True
    assert s.is_rk4 is True
    assert s.solver_type == "Runge-Kutta 4"
    assert s.get(SettingsModel.ATTR_CORE_PROGRAM_OPTION) == 1

    s.time_step = 0.05
    assert s.time_step == 0.05
    assert s.get(SettingsModel.ATTR_TIME_STEP) == "0.05"

    s.setup_script = "x := 10; y := 20;"
    assert s.setup_script == "x := 10; y := 20;"
    assert s.get(SettingsModel.ATTR_SETUP_SCRIPT) == "x := 10; y := 20;"

    s.model_in_animation = True
    assert s.model_in_animation is True
    print("✓ SettingsModel defaults and setters verified successfully.")


def test_transaction_queue():
    print("\n--- 2. Testing Document Transaction Queue ---")
    doc = Document()
    events_received = []

    def observer(name, data):
        events_received.append((name, data))

    NotificationCenter.default_center().add_observer("test_event", observer)

    # Khi chưa vào transaction: thông báo phát tức thì
    doc.post_notification("test_event", "immediate")
    assert len(events_received) == 1
    assert events_received[0] == ("test_event", "immediate")
    events_received.clear()

    # Trong transaction: thông báo phải được giữ lại
    doc.begin_transaction()
    assert doc.is_transaction() is True
    doc.post_notification("test_event", "batch_1")
    doc.post_notification("test_event", "batch_2")
    assert len(events_received) == 0, "Events should be queued during transaction"

    # Kết thúc transaction: toàn bộ sự kiện được xả đồng loạt
    doc.end_transaction()
    assert doc.is_transaction() is False
    assert len(events_received) == 2
    assert events_received[0] == ("test_event", "batch_1")
    assert events_received[1] == ("test_event", "batch_2")
    events_received.clear()

    # Kiểm tra Python context manager
    with doc.transaction():
        assert doc.is_transaction() is True
        doc.post_notification("test_event", "context_1")
        assert len(events_received) == 0

    assert doc.is_transaction() is False
    assert len(events_received) == 1
    assert events_received[0] == ("test_event", "context_1")

    NotificationCenter.default_center().remove_observer("test_event", observer)
    print("✓ Document Transaction Queue verified successfully.")


def test_query_helpers():
    print("\n--- 3. Testing Document Query Helpers ---")
    doc = Document()

    # Thêm các Node PM mẫu
    w_const = WidgetModel("c1", "de.uniwuerzburg.physik.pakma.gui.widget.PMConstantWidget")
    w_func = WidgetModel("f1", "de.uniwuerzburg.physik.pakma.gui.widget.PMFunctionWidget")
    w_cum = WidgetModel("a1", "de.uniwuerzburg.physik.pakma.gui.widget.PMCumulateWidget")
    w_var = WidgetModel("v1", "de.uniwuerzburg.physik.pakma.gui.widget.PMVariationWidget")
    w_meas = WidgetModel("m1", "de.uniwuerzburg.physik.pakma.gui.widget.PMMeasureWidget")
    w_adopt = WidgetModel("ad1", "de.uniwuerzburg.physik.pakma.gui.widget.PMAdoptWidget")
    w_steer = WidgetModel("st1", "de.uniwuerzburg.physik.pakma.gui.widget.PMSteerWidget")
    w_trig = WidgetModel("tr1", "de.uniwuerzburg.physik.pakma.gui.widget.PMTriggerWidget")

    for w in (w_const, w_func, w_cum, w_var, w_meas, w_adopt, w_steer, w_trig):
        doc.put(w)

    assert len(doc.get_pm_widgets()) == 8
    assert len(doc.get_constant_models()) == 1 and doc.get_constant_models()[0].name == "c1"
    assert len(doc.get_function_models()) == 1 and doc.get_function_models()[0].name == "f1"
    assert len(doc.get_accumulator_models()) == 1 and doc.get_accumulator_models()[0].name == "a1"
    assert len(doc.get_cumulate_models()) == 1 and doc.get_cumulate_models()[0].name == "a1"
    assert len(doc.get_variation_models()) == 1 and doc.get_variation_models()[0].name == "v1"
    assert len(doc.get_measure_models()) == 1 and doc.get_measure_models()[0].name == "m1"
    assert len(doc.get_adopt_models()) == 1 and doc.get_adopt_models()[0].name == "ad1"
    assert len(doc.get_steer_models()) == 1 and doc.get_steer_models()[0].name == "st1"
    assert len(doc.get_trigger_models()) == 1 and doc.get_trigger_models()[0].name == "tr1"

    # Kiểm tra truy vấn Document.get("__SETTINGS__")
    assert doc.get("__SETTINGS__") is doc.settings
    assert doc.get("c1") is w_const
    print("✓ Document Query Helpers verified successfully.")


def test_roundtrip_settings_with_demo():
    print("\n--- 4. Testing __SETTINGS__ Persistence Round-Trip ---")
    demo_file = os.path.join(pakma_root, "..", "demo-pap", "gekpendel.pap")
    assert os.path.exists(demo_file), f"Demo file not found: {demo_file}"

    doc = DocumentReader.read_from_file(demo_file)
    assert doc.settings is not None
    assert doc.settings.name == "__SETTINGS__"

    end_time_orig = doc.settings.end_time
    time_step_orig = doc.settings.time_step
    setup_script_orig = doc.settings.setup_script
    print(f"Loaded gekpendel.pap: end_time={end_time_orig}, dt={time_step_orig}, setup_script length={len(setup_script_orig)}")
    assert end_time_orig == 40.0, f"Expected 40.0, got {end_time_orig}"
    assert time_step_orig == 0.1, f"Expected 0.1, got {time_step_orig}"
    assert "ButtonWidget1" in setup_script_orig, "Expected ButtonWidget1 in setupScript"

    # Lưu ra tệp tạm và nạp lại
    with tempfile.NamedTemporaryFile(suffix=".pap", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        success = DocumentWriter.write_to_file(doc, tmp_path, compress=True)
        assert success is True, "Failed to write document"

        doc2 = DocumentReader.read_from_file(tmp_path)
        assert doc2.settings.end_time == end_time_orig
        assert doc2.settings.time_step == time_step_orig
        assert doc2.settings.setup_script == setup_script_orig
        assert len(doc2.model.widgets) == len(doc.model.widgets)
        assert len(doc2.connections_data) == len(doc.connections_data)
        print("✓ Round-trip preservation of __SETTINGS__ and full project verified 100%.")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def test_pm_consistency_dialog():
    print("\n--- 5. Testing PMConsistencyDialog ---")
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    dlg = PMConsistencyDialog(iCS=3, iTI=1, iSE=0, iTL=2)
    assert dlg.txt_cs.text() == "3"
    assert dlg.txt_ti.text() == "1"
    assert dlg.txt_se.text() == "0"
    assert dlg.txt_tl.text() == "2"
    assert dlg.windowTitle() == "Consistency test failed"

    dlg.initialize_fields(0, 0, 4, 1)
    assert dlg.txt_cs.text() == "0"
    assert dlg.txt_se.text() == "4"
    assert dlg.txt_tl.text() == "1"
    dlg.close()
    print("✓ PMConsistencyDialog layout and fields verified successfully.")


if __name__ == "__main__":
    test_settings_model()
    test_transaction_queue()
    test_query_helpers()
    test_roundtrip_settings_with_demo()
    test_pm_consistency_dialog()
    print("\n========================================================")
    print(">>> ALL PHASE 3 COMPLETION TESTS PASSED SUCCESSFULLY! <<<")
    print("========================================================")
