# -*- mode: python ; coding: utf-8 -*-
# Hace dist/Fresnel2.exe, un solo archivo con todo adentro:   pyinstaller UI.spec

a = Analysis(
    ['UI.py'],
    datas=[('Data', 'Data'), ('UI.html', '.'), ('oco.ico', '.')],
    excludes=['tkinter', 'matplotlib', 'PIL', 'pandas', 'IPython', 'pytest'],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='Fresnel2',
    icon='oco.ico',
    console=False,
    upx=False,
)
