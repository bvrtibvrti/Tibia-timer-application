# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['Timer.pyw'],
    pathex=[],
    binaries=[],
    datas=[
        ('images/rest images/Tibia icon.png', 'images/rest images'),
        ('images/rest images/Tibia Timer icon.png', 'images/rest images'),
        ('images/rest images/Tibia Timer icon.ico', 'images/rest images'),
        ('images/amulets', 'images/amulets'),
        ('images/rings', 'images/rings'),
        ('images/imbuing', 'images/imbuing'),
        ('images/potion icons', 'images/potion icons'),
        ('sounds/voice', 'sounds/voice'),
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
    a.binaries,
    a.datas,
    [],
    name='Tibia Timer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    icon='images/rest images/Tibia Timer icon.ico',
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
