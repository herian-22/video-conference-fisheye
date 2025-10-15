# -*- mode: python ; coding: utf-8 -*-
import os
import mediapipe

here = os.path.abspath(os.path.dirname(__file__))

# mediapipe data
mediapipe_modules = os.path.join(os.path.dirname(mediapipe.__file__), 'modules')

# sumber & aset
src_dir = os.path.join(here, 'src')
main_py = os.path.join(src_dir, 'main.py')
icon_path = os.path.join(src_dir, 'assets', 'icons', 'moil.ico')
dll_glob = os.path.join(src_dir, 'models', 'util', 'moildev', 'dll', '*.*')

a = Analysis(
    [main_py],
    pathex=[src_dir],
    binaries=[(dll_glob, 'models/util/moildev/dll')],  # glob ok di Windows & Linux
    datas=[
        (mediapipe_modules, 'mediapipe/modules'),
        (os.path.join(src_dir, 'assets', 'icons'), 'assets/icons'),
        (os.path.join(src_dir, 'models', 'util'), 'models/util'),
        (os.path.join(src_dir, 'assets'), 'assets'),
        ('version.txt', '.'),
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
    icon=[icon_path],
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
