"""GREIP launcher.

Run:  python run_greip.py
Data lives in ~/GREIP  (portable, survives app moves and .exe packaging).
On first run, a synthetic demo session is imported so the app is not empty.
"""
from __future__ import annotations

import sys
from pathlib import Path

# make 'greip' importable whether run from source or a PyInstaller bundle
BASE = Path(__file__).resolve().parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

from PySide6.QtWidgets import QApplication  # noqa: E402

from greip.ui.main_window import MainWindow, load_theme  # noqa: E402


def data_dir() -> Path:
    d = Path.home() / "GREIP"
    d.mkdir(parents=True, exist_ok=True)
    return d


def seed_demo(window: MainWindow):
    """Import the bundled synthetic session once, so a fresh install has
    something to look at. Safe to fail silently."""
    db = window.db
    if db.projects():
        return
    try:
        from greip.core.import_wizard import ImportWizard
        from greip.core import kpi
        demo = BASE / "sample_data" / "demo_session.vbo"
        if not demo.exists():
            return
        pid = db.add_project("Demo project", "Auto-created on first run.")
        wiz = ImportWizard(str(demo))
        wiz.load(); wiz.map_channels(verbose=False)
        wiz.detect_and_clean_faults(verbose=False)
        sid = db.add_session(pid, "Synthetic demo lap", wiz.df,
                             source_file=str(demo), track="Synthetic",
                             car="GT3 demo", driver="Demo",
                             fault_report=wiz.fault_report)
        for lapinfo in wiz.detect_laps(min_samples=500):
            lap = wiz.get_lap(lapinfo["lap_number"])
            lid = db.add_lap(sid, lapinfo["lap_number"], lapinfo["n_samples"],
                             lapinfo["duration_s"], float(lap["dist_m"].iloc[-1]))
            db.add_kpis(lid, {k: v for k, v in kpi.all_lap_kpis(lap).items()
                              if isinstance(v, (int, float))})
            db.add_corners(lid, kpi.classify_apexes(lap, kpi.detect_corners(lap)))
        window.copilot.refresh_retriever()
        window.ctx.set_session(sid)   # open it so pages show data on first launch
    except Exception as e:  # pragma: no cover
        print(f"(demo seed skipped: {e})")


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("GREIP")
    load_theme(app)
    window = MainWindow(data_dir())
    seed_demo(window)
    window.ctx.data_changed.emit()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
