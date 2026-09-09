import os

jpakma_dir = r"d:\tam\stu\reverse\PAKMA\JPAKMA\de\uniwuerzburg\physik\pakma"
pypakma_dir = r"d:\tam\stu\reverse\PAKMA\PyPAKMA_2"

packages = [
    ("pakma (root)", "", ""),
    ("gui", "gui", "gui"),
    ("gui/action", "gui/action", "gui/action"),
    ("gui/command", "gui/command", "gui/command"),
    ("gui/control", "gui/control", "gui/control"),
    ("gui/dlg", "gui/dlg", "gui/dlg"),
    ("gui/util", "gui/util", "gui/util"),
    ("gui/widget", "gui/widget", "gui/widget"),
    ("gui/widget/gauges", "gui/widget/gauges", "gui/widget/gauges"),
    ("gui/widget/graphwidget", "gui/widget/graphwidget", "gui/widget/graphwidget"),
    ("gui/widget/plotter3d", "gui/widget/plotter3d", "gui/widget/plotter3d"),
    ("model", "model", "model"),
    ("pme", "pme", "pme"),
    ("pme/script", "pme/script", "pme/script"),
    ("measle", "measle", "measle"),
    ("measle/dev", "measle/dev", "measle/dev"),
    ("measle/util", "measle/util", "measle/util"),
    ("svg", "svg", "svg"),
    ("util", "util", "util"),
    ("util/convert", "util/convert", "util/convert"),
    ("util/io", "util/io", "util/io"),
    ("util/xml", "util/xml", "util/xml"),
]

print(f"{'STT':<3} | {'Package':<25} | {'Java':<6} | {'Py Total':<8} | {'Py Code':<8} | {'Ti le Code/Java':<15}")
print("-" * 75)

total_java = 0
total_py = 0
total_py_code = 0

for idx, (label, j_sub, py_sub) in enumerate(packages, 1):
    j_path = os.path.join(jpakma_dir, j_sub) if j_sub else jpakma_dir
    py_path = os.path.join(pypakma_dir, py_sub) if py_sub else pypakma_dir

    j_files = [f for f in os.listdir(j_path) if f.endswith(".java") and os.path.isfile(os.path.join(j_path, f))] if os.path.exists(j_path) else []
    py_files = [f for f in os.listdir(py_path) if f.endswith(".py") and os.path.isfile(os.path.join(py_path, f))] if os.path.exists(py_path) else []
    py_code = [f for f in py_files if f != "__init__.py"]

    total_java += len(j_files)
    total_py += len(py_files)
    total_py_code += len(py_code)

    ratio = f"{len(py_code)}/{len(j_files)} ({len(py_code)/len(j_files)*100:.1f}%)" if j_files else "N/A"
    print(f"{idx:<3} | {label:<25} | {len(j_files):<6} | {len(py_files):<8} | {len(py_code):<8} | {ratio:<15}")

print("-" * 75)
pct = (total_py_code / total_java * 100) if total_java else 0
print(f"{'':<3} | {'TONG CONG':<25} | {total_java:<6} | {total_py:<8} | {total_py_code:<8} | {total_py_code}/{total_java} ({pct:.1f}%)")
