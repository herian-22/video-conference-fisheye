# -*- mode: python ; coding: utf-8 -*-
import os
import mediapipe

# Where mediapipe keeps its graph/data files
mediapipe_modules = os.path.join(os.path.dirname(mediapipe.__file__), 'modules')

a = Analysis(
    ['src\\main.py'],
    pathex=['src'],
    binaries=[('src/models/util/moildev/dll\\*.*', 'models/util/moildev/dll')],
    datas=[(mediapipe_modules, 'mediapipe/modules'), ('src/assets/icons', 'assets/icons'), ('src/models/util', 'models/util'), ('src/assets', 'assets'), ('version.txt', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='FisheyeVideoConferenceSystem',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['src\\assets\\icons\\moil.ico'],
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='FisheyeVideoConferenceSystem',
)
