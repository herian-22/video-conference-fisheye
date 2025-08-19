# -*- mode: python ; coding: utf-8 -*-
import mediapipe
import os
mediapipe_modules = os.path.join(os.path.dirname(mediapipe.__file__), 'modules')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        (mediapipe_modules, 'mediapipe/modules'),
        ('assets/icons', 'assets/icons'),
        ('models/util', 'models/util'),
        ('assets', 'assets'),
        ('version.txt', '.')
        ],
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
    icon=['assets\\icons\\moil.ico'],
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
