# -*- mode: python ; coding: utf-8 -*-
# Hace dist/Schrodinger-Poisson.exe, un solo archivo con todo adentro:   pyinstaller UI.spec

a = Analysis(
    ['UI.py'],
    datas=[('UI.html', '.'), ('gato.ico', '.')],
    excludes=['tkinter', 'PyQt5', 'PyQt6', 'PySide2', 'PySide6', 'pandas', 'IPython', 'pytest'],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='Schrodinger-Poisson',
    icon='gato.ico',
    console=False,
    upx=False,
)
