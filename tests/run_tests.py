"""GREIP integration tests -- plain asserts, no pytest required.

Run:  python tests/run_tests.py
Covers: synthetic generation, import + channel mapping, fault detection,
lap detection, KPIs, corner detection, DB round-trip, retrieval, and the
copilot's graceful no-key path.
"""
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from greip.core.database import Database
from greip.core.import_wizard import ImportWizard
from greip.core import kpi, synth_data
from greip.ai.copilot import Copilot


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)
    print(f"  ok: {msg}")


def test_pipeline():
    print("test_pipeline")
    tmp = Path(tempfile.mkdtemp())
    vbo = tmp / "demo.vbo"
    synth_data.write_vbo(str(vbo), n_laps=3)
    check(vbo.exists(), "synthetic .vbo generated")

    wiz = ImportWizard(str(vbo))
    wiz.load()
    wiz.map_channels(verbose=False)
    check("speed_kmh" in wiz.df.columns, "channel mapping produced canonical names")
    check("acc_lat_g" in wiz.df.columns, "acceleration channel mapped")

    flagged = wiz.detect_and_clean_faults(verbose=False)
    check(int(flagged.sum()) >= 1, "planted sensor fault was detected")

    laps = wiz.detect_laps(min_samples=500)
    check(len(laps) == 3, f"3 laps auto-detected (got {len(laps)})")

    lap = wiz.get_lap(laps[0]["lap_number"])
    k = kpi.all_lap_kpis(lap)
    check(90 < k["lap_time_s"] < 120, "lap time in plausible range")
    check(k["lat_g_max"] <= 3.0, "max lateral G physically plausible after cleaning")
    check(0 <= k["pct_full_throttle"] <= 100, "throttle percentage sane")

    corners = kpi.classify_apexes(lap, kpi.detect_corners(lap))
    check(len(corners) >= 5, f"corners detected ({len(corners)})")
    check(all("apex_type" in c for c in corners), "every corner classified")


def test_database_roundtrip():
    print("test_database_roundtrip")
    tmp = Path(tempfile.mkdtemp())
    db = Database(tmp)
    pid = db.add_project("P")
    vbo = tmp / "d.vbo"
    synth_data.write_vbo(str(vbo), n_laps=2)
    wiz = ImportWizard(str(vbo))
    wiz.load(); wiz.map_channels(verbose=False); wiz.detect_and_clean_faults(verbose=False)
    sid = db.add_session(pid, "S", wiz.df, fault_report=wiz.fault_report)

    for li in wiz.detect_laps(min_samples=500):
        lap = wiz.get_lap(li["lap_number"])
        lid = db.add_lap(sid, li["lap_number"], li["n_samples"],
                         li["duration_s"], float(lap["dist_m"].iloc[-1]))
        db.add_kpis(lid, {k: v for k, v in kpi.all_lap_kpis(lap).items()
                          if isinstance(v, (int, float))})
        db.add_corners(lid, kpi.classify_apexes(lap, kpi.detect_corners(lap)))

    check(len(db.laps(sid)) == 2, "laps persisted")
    df = db.session_dataframe(sid)
    check(df is not None and len(df) > 4000, "telemetry pickle round-trips")
    trend = db.kpi_trend("lap_time_s")
    check(len(trend) == 2, "KPI trend query returns both laps")


def test_copilot_graceful():
    print("test_copilot_graceful")
    tmp = Path(tempfile.mkdtemp())
    db = Database(tmp)
    db.add_note("Note", "Softened front ARB; understeer reduced.")
    cop = Copilot(db)
    hits = cop.retriever.query("understeer braking valley")
    check(len(hits) >= 1, "retrieval returns knowledge/notes")

    db.set_setting("ai_engine", "groq")
    db.set_setting("groq_api_key", "")
    ok, msg = cop.ask("test question", None)
    check(not ok and "key" in msg.lower(), "no-key path fails gracefully, no crash")


def main():
    tests = [test_pipeline, test_database_roundtrip, test_copilot_graceful]
    failed = 0
    for t in tests:
        try:
            t()
        except AssertionError as e:
            print(f"  FAIL: {e}")
            failed += 1
    print()
    if failed:
        print(f"{failed} test group(s) FAILED")
        sys.exit(1)
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
