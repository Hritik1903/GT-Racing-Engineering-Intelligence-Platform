# PyInstaller spec for GREIP -- build with:  pyinstaller --noconfirm GREIP.spec
# Produces a windowed onedir app at dist/GREIP/GREIP.exe
# ruff: noqa

from PyInstaller.utils.hooks import collect_submodules

block_cipher = None

# data files that must ship alongside the code (path_on_disk, path_in_bundle)
datas = [
    ("assets/theme.qss", "assets"),
    ("greip/ai/knowledge", "greip/ai/knowledge"),
    ("sample_data/demo_session.vbo", "sample_data"),
]

# make sure the sklearn / scipy / matplotlib backends come along
hiddenimports = (
    collect_submodules("sklearn")
    + collect_submodules("scipy")
    + ["matplotlib.backends.backend_qtagg"]
)

a = Analysis(
    ["run_greip.py"],
    pathex=["."],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "PyQt5", "PyQt6"],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="GREIP",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,          # windowed app, no console
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="GREIP",
)
