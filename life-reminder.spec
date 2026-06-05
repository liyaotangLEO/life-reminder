# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for 生命余额便笺 (Life Reminder Sticky Note)

Uses --onedir mode because pywebview + pythonnet (clr_loader)
needs to load .NET DLLs from a stable path, which --onefile breaks
(since --onefile extracts to a random tempfile each run).
"""

import os

block_cipher = None

# Project root = directory containing this .spec file
ROOT = os.path.abspath('.')

a = Analysis(
    [os.path.join(ROOT, 'app.py')],
    pathex=[],
    binaries=[],
    datas=[
        # (source, dest_inside_bundle)
        (os.path.join(ROOT, 'app', 'renderer', 'index.html'),
         os.path.join('app', 'renderer')),
        (os.path.join(ROOT, 'icon.ico'), '.'),
    ],
    hiddenimports=[
        # pywebview Windows backend
        'webview',
        'webview.platforms.winforms',
        'clr_loader',
        'pythonnet',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Trim unnecessary modules to reduce bundle size
        # NOTE: do NOT exclude distutils — setuptools/pythonnet depends on it
        'tkinter', 'unittest', 'xmlrpc', 'pydoc', 'doctest',
        'lib2to3', 'multiprocessing',
    ],
    noarchive=False,
    cipher=block_cipher,
)

pyz = PYZ(a.pure, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # --onedir: binaries go into COLLECT instead
    name='生命余额便笺',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,           # No console window (production)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ROOT, 'icon.ico'),
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='生命余额便笺',
)
