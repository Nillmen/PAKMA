# -*- coding: utf-8 -*-
"""TC7-113..TC7-116: Bo sinh ma PASCL bun chuoi lenh thiet bi do (0.8.10).

Ban Java MeasleScripter.java hop nhat lenh do luong vao kich ban tu dong:
setupMeasurement/openMeasurementChannels/startMeasurement trong
setupAnimation, { Var } := getMeasurement() moi nhip vong lap chinh,
stopMeasurement/tidyupMeasurement dau tidyupAnimation. PyPAKMA truoc day
driver + MeasleManager + 7 ham built-in da du wired nhung bo sinh ma
khong phat ra cac dong lenh do, nen duong SCRIPT khong bao gio chay.

  TC7-113  Co PM Measure cam bien -> du 7 dong lenh duoc phat sinh, dung vi tri.
  TC7-114  Khong co Measure -> kich ban sach, khong dong measle nao.
  TC7-115  Measure loai khong phai cam bien (measureType=6) -> bo qua.
  TC7-116  Dong `{ A, B } := getMeasurement();` sinh ra parse duoc PASCL.
"""
from model.document import Document
from model.widget_model import WidgetModel
from pme.measle_scripter import MeasleScripter
from pme.pms_script_generator import PMScriptGenerator
from pme.script.ast_nodes import MultiAssignNode, ProgramNode
from pme.script.pascl_parser import PASCLParser
from pme.script.pascl_scanner import PASCLScanner
from util.constants import ATTR_MEASURE_CHANNEL, ATTR_MEASURE_TYPE


def _doc_with_measures(*specs) -> Document:
    """Tao tai lieu gom cac PM Measure (ten, kenh, measureType hoac None=mac dinh 9)."""
    doc = Document()
    for name, channel, mtype in specs:
        wm = WidgetModel(name, "PMMeasureWidget")
        if mtype is not None:
            wm.put(ATTR_MEASURE_TYPE, mtype)
        if channel:
            wm.put(ATTR_MEASURE_CHANNEL, channel)
        doc.put(wm)
    return doc


# ----------------------------------------------------------------------------
# TC7-113 — dua hai kenh cam bien: day du 7 dong lenh o dung vi tri
# ----------------------------------------------------------------------------
def test_tc7_113_generator_injects_measurement_lines():
    doc = _doc_with_measures(
        ("Messung1", "Spannung U1", None),
        ("Messung2", "Strom I1", 9),
    )
    script = PMScriptGenerator(doc).generate_script()

    assert "setupMeasurement();" in script
    assert 'openMeasurementChannels( "Spannung U1", "Strom I1" );' in script
    # chu ky lay mau = buoc tich phan * 1000 ms (giong Java: d + params.integrator)
    assert "startMeasurement( dt*1000 );" in script
    assert "{ Messung1, Messung2 } := getMeasurement();" in script
    assert "stopMeasurement();" in script
    assert "tidyupMeasurement();" in script

    # update xuat hien DUNG 2 noi: cuoi vong lap chinh + cuoi setupAnimation
    assert script.count("{ Messung1, Messung2 } := getMeasurement();") == 2

    # vi tri: setup/measure nam TRONG setupAnimation, tidyup TRONG tidyupAnimation
    setup_start = script.index("sub setupAnimation()")
    setup_end = script.index("sub tidyupAnimation()")
    tidyup_start = script.index("sub tidyupAnimation()")
    assert setup_start < script.index("setupMeasurement();") < setup_end
    assert script.index("stopMeasurement();") > tidyup_start
    # dong getMeasurement dau tien nam TRUOC sub updateAnimation (vong lap chinh)
    assert script.index("{ Messung1, Messung2 } := getMeasurement();") < script.index(
        "sub updateAnimation()")


# ----------------------------------------------------------------------------
# TC7-114 — tai lieu khong co Measure: kich ban khong nhem dong measle nao
# ----------------------------------------------------------------------------
def test_tc7_114_no_measure_no_injection():
    script = PMScriptGenerator(Document()).generate_script()

    for token in ("setupMeasurement", "openMeasurementChannels", "startMeasurement",
                  "getMeasurement", "stopMeasurement", "tidyupMeasurement"):
        assert token not in script


# ----------------------------------------------------------------------------
# TC7-115 — Measure loai GUI (measureType=6) khong lay tu thiet bi -> bo qua
# ----------------------------------------------------------------------------
def test_tc7_115_non_sensor_measure_skipped():
    doc = _doc_with_measures(("Anzeige1", "Kanal", 6))
    script = PMScriptGenerator(doc).generate_script()

    assert "setupMeasurement();" not in script
    assert "getMeasurement()" not in script

    # Dao lai: cung topology do, loai 9 (mac dinh) thi co
    doc9 = _doc_with_measures(("Anzeige1", "Kanal", None))
    from pme.model_topology import ModelTopology
    ms = MeasleScripter(None, ModelTopology(doc9))
    assert ms.variables == ["Anzeige1"]
    assert ms.channels == ["Kanal"]
    ms6 = MeasleScripter(None, ModelTopology(doc))
    assert ms6.has_measurement() is False


# ----------------------------------------------------------------------------
# TC7-116 — dong phan rã getMeasurement sinh ra la PASCL hop le
# ----------------------------------------------------------------------------
def test_tc7_116_multi_assign_line_parses():
    doc = _doc_with_measures(
        ("Messung1", "Spannung U1", None),
        ("Messung2", "Strom I1", None),
    )
    script = PMScriptGenerator(doc).generate_script()
    line = next(l.strip() for l in script.splitlines()
                if "getMeasurement();" in l and l.strip().startswith("{"))
    assert line == "{ Messung1, Messung2 } := getMeasurement();"

    program = PASCLParser(PASCLScanner(line).tokenize()).parse()
    assert isinstance(program, ProgramNode)
    assert len(program.statements) == 1
    stmt = program.statements[0]
    assert isinstance(stmt, MultiAssignNode)
    assert [t.name for t in stmt.targets] == ["Messung1", "Messung2"]
