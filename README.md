# GREIP — GT Racing Engineering Intelligence Platform

An offline-first desktop application for GT racing telemetry analysis. Import a
session, and GREIP segments corners, computes driver-performance KPIs from
established race-engineering methodology, and lets you interrogate the data
through an AI copilot that draws on your own laps and notes.

Built with PySide6, pandas/SciPy, matplotlib and scikit-learn. The core runs
fully offline; the AI copilot uses a cloud model by default with an optional
local fallback.

![Corner Analysis](docs/screenshots/03_corners.png)

---

## Why this exists

Race engineers translate a driver's subjective feel into objective numbers.
GREIP encodes that workflow: the physics of the friction circle, the shape of a
good braking trace, the difference between an early and a late apex — turned
into metrics you can track across laps and sessions. It grew out of hands-on GT3
telemetry work and the race-engineering methodology taught in programmes like
Dallara Academy and applied at teams like RGB Racing.

The analysis **assists** engineering judgment; it does not replace it. Every
inference (a "low-performance corner", an "aggressive brake application") is
framed as something to investigate.

---

## Features

**Telemetry Viewer** — eight synchronised channel traces vs distance, with an
interactive Plotly view on demand.

![Telemetry Viewer](docs/screenshots/02_telemetry.png)

**Corner Analysis** — per-corner entry/apex/exit speeds, brake and lateral-G
peaks, apex classification (early / mid / late), and the g-g diagram showing how
close the car runs to the edge of the adhesion ellipse.

**Lap Comparison** — two laps overlaid on a common distance axis with a true
time-delta trace showing exactly where one lap gains or loses.

![Lap Comparison](docs/screenshots/05_lapcompare.png)

**Driver Analytics** — the 4×4 driver-evaluation matrix (throttle, brake,
gearshift, steering × performance, smoothness, response, consistency) with a
radar "driver signature". Consistency is computed as the variation of each
metric across all laps in the session.

![Driver Analytics](docs/screenshots/04_driver.png)

**Event Detection** — sensor faults flagged and cleaned at import, plus notable
driver events (hard/late brake applications, coast gaps).

**Trend Analysis** — any stored KPI plotted across every lap of every session.

**Vehicle Performance** — corner-weight / cross-weight and wheel-rate / ride-
frequency / damping-ratio calculators, with the frequency read against the
standard street / aero / high-downforce bands.

**Strategy Dashboard** — an endurance stint planner: race length, lap time, tyre
degradation and pit loss in; stint-by-stint plan out.

**Engineering Notebook** — setup changes and debriefs, searchable by the copilot.

**Engineering Reports** — a one-click standalone HTML session report (print to
PDF from the browser).

**Engineering Copilot** — ask questions about the open session in natural
language. Retrieval-augmented over your lap KPIs, corner tables, notebook and a
built-in engineering knowledge base.

---

## Module status — honest state

This is an active portfolio project. What works end-to-end vs. what is scoped
but partial:

| Module | Status | Notes |
|---|---|---|
| Import Wizard (VBOX `.vbo`) | **Working** | Validated on real GT3 data. Channel mapping is plausibility-checked; sensor faults detected via boundary-value + GPS-kinematic cross-check. |
| Telemetry Viewer | **Working** | matplotlib embedded; Plotly interactive export. |
| Corner Analysis | **Working** | Corner segmentation + apex classification + g-g diagram. |
| Lap Comparison | **Working** | Distance-resampled time delta. |
| Driver Analytics | **Working** | 4×4 matrix + consistency + radar. |
| Event Detection | **Working** | Fault report + brake-event detection. |
| Trend Analysis | **Working** | KPI across sessions. |
| Vehicle Performance | **Working** | Live setup calculators. |
| Strategy Dashboard | **Working** | Stint planner. |
| Engineering Notebook | **Working** | Feeds copilot retrieval. |
| Engineering Reports | **Working** | HTML export. |
| Copilot (Groq cloud) | **Working** | Needs an API key (free tier available). |
| Copilot (Ollama offline) | **Scoped** | Sized for 16 GB / no-GPU (7–8B Q4). Selectable in Settings; requires a local Ollama install. |
| Import: other formats | **Planned** | Schema has room for MoTeC/AiM/Pi aliases; only VBOX populated today. Cosworth `.pds` is a proprietary binary — see note below. |
| Sample-rate from header | **Planned** | Currently assumes 25 Hz (correct for the test data). |
| GPS start/finish lap split | **Planned** | Used when a file has no lap-number channel; stubbed today. |

---

## Install & run (source)

Requires **Python 3.11+**.

### Windows (easiest)

Double-click **`run_greip.bat`**. On first run it creates a local virtual
environment, installs dependencies, and launches the app. Subsequent runs just
launch.

### Any platform (manual)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt
python run_greip.py
```

On first launch GREIP creates a data folder at `~/GREIP` and imports a bundled
**synthetic** demo session so nothing is empty. (The demo data is generated by
`greip/core/synth_data.py` — no real telemetry ships in this repo.)

---

## Build a Windows executable

On Windows, double-click **`build_exe.bat`** (or run `pyinstaller --noconfirm
GREIP.spec`). Output lands at **`dist\GREIP\GREIP.exe`**.

> The `.exe` must be built on Windows — PyInstaller does not cross-compile from
> Linux/macOS. The spec and build script are provided so the build is one click.

---

## Configure the AI Copilot

The copilot works with either engine; set it in **Settings**.

**Groq (default, cloud).** Get a free API key at
[console.groq.com](https://console.groq.com/keys), then either:
- paste it into Settings, or
- set the `GROQ_API_KEY` environment variable, or
- copy `.env.example` to `.env` and fill it in.

The key is stored in your local `~/GREIP` data folder and is **git-ignored** —
it never enters the repository.

**Ollama (optional, offline).** Install [Ollama](https://ollama.com), pull a
model sized for your machine, and select "ollama" in Settings:

```bash
ollama pull llama3.1:8b-instruct-q4_K_M
```

For a 16 GB, no-GPU machine, a 7–8B model at Q4_K_M is the practical ceiling
(≈6–12 tokens/s on CPU). Keep the context modest.

---

## Architecture

```
run_greip.py                     # entry point: data dir, demo seed, launch
greip/
  core/
    database.py                  # SQLite; telemetry stored as pickle
    channel_schema.py            # canonical channel table (per-logger scaling)
    import_wizard.py             # load -> map -> clean faults -> detect laps
    kpi.py                       # all driver-performance formulas
    synth_data.py                # synthetic .vbo generator (demo data)
  ai/
    copilot.py                   # TF-IDF retrieval + Groq/Ollama clients
    knowledge/                   # engineering reference notes (RAG corpus)
  ui/
    main_window.py               # sidebar + stacked pages
    widgets.py                   # shared: AppContext, charts, KPI cards
    pages/                       # one module per feature area
assets/theme.qss                 # pit-wall visual theme
sample_data/demo_session.vbo     # generated demo lap
tests/run_tests.py               # plain-assert integration tests
```

**Design choices worth noting:**
- **matplotlib is embedded; Plotly is opened in the browser.** This keeps the
  packaged app small and avoids the fragility of bundling a web engine, while
  still offering interactive charts on demand.
- **Retrieval defaults to TF-IDF (scikit-learn).** No `torch` in the base
  install, so the app stays lightweight and starts fast.
  `sentence-transformers` + ChromaDB are a documented optional upgrade.
- **Telemetry is stored as pickle**, keyed from SQLite metadata — simple and
  fast for single-user desktop use.

Run the tests:

```bash
python tests/run_tests.py
```

---

## Data & privacy

- No real, proprietary telemetry ships in this repository. The demo session is
  synthetic.
- Your imported sessions, database and API key live only in `~/GREIP` on your
  machine.
- Cosworth Pi Toolbox `.pds` files are a proprietary binary format. GREIP works
  from plain-text exports (VBOX `.vbo` today); decoding `.pds` numeric streams
  requires Cosworth's own tools and is intentionally out of scope.
- When you ask the **cloud** copilot a question, the relevant session summary and
  your question are sent to the configured provider. Use the **Ollama** engine
  for fully offline operation.

---

## Acknowledgements

Methodology reflects widely-taught race-engineering practice (friction-circle
analysis, brake- and throttle-trace interpretation, apex classification, ride-
frequency targets). The knowledge base is written in original wording; no
third-party training material is reproduced.

## License

MIT — see [LICENSE](LICENSE).
