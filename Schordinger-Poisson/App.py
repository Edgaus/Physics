"""
Schrödinger-Poisson como programa de escritorio: la interfaz de UI.py en su propia ventana.

    pip install PySide6
    python App.py

El ejecutable se hace con los comandos de "Code to create Executable.txt".
"""
import os
import sys
import threading
from pathlib import Path

from PySide6.QtCore import QObject, QSettings, QStandardPaths, QUrl, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

ESPERA = """<body style="margin:0;height:100vh;display:grid;place-items:center;background:#292a2f;color:#ece8df;
font:18px Segoe UI,sans-serif">Abriendo Schrödinger-Poisson…</body>"""


class Solver(QObject):
    """Carga UI.py (numpy, scipy y matplotlib tardan) y atiende la página sin congelar la ventana."""
    listo = Signal(int)
    fallo = Signal(str)

    def correr(self):
        try:
            import UI
            try:
                servidor = UI.iniciar(8765)
            except OSError:                 # ya hay otra ventana abierta
                servidor = UI.iniciar(0)
        except Exception as e:
            return self.fallo.emit(f"{type(e).__name__}: {e}")
        self.listo.emit(servidor.server_port)
        servidor.serve_forever()


def descargar(d):
    """Word, imagen, CSV y estructuras: preguntar dónde guardarlos, empezando en la última carpeta."""
    ajustes = QSettings("Edgaus", "Schrodinger-Poisson")
    carpeta = ajustes.value("carpeta") or QStandardPaths.writableLocation(QStandardPaths.DocumentsLocation)
    ruta, _ = QFileDialog.getSaveFileName(ventana, "Guardar", str(Path(carpeta) / d.downloadFileName()))
    if not ruta:
        return d.cancel()
    ruta = Path(ruta)
    ajustes.setValue("carpeta", str(ruta.parent))
    d.setDownloadDirectory(str(ruta.parent))
    d.setDownloadFileName(ruta.name)
    d.stateChanged.connect(lambda estado: estado == d.DownloadState.DownloadInterrupted and QMessageBox.warning(
        ventana, "Guardar", f"No se pudo guardar {ruta.name}.\nSi está abierto en otro programa, ciérralo y vuelve a intentar."))
    d.accept()


if __name__ == "__main__":
    if sys.platform == "win32":             # para que la barra de tareas muestre el gato y no el ícono de Python
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("proyecto.schrodinger-poisson.edgaus")

    app = QApplication(sys.argv)
    app.setApplicationName("Schrodinger-Poisson")
    if getattr(sys, "frozen", False):       # en la carpeta temporal de PyInstaller, matplotlib rehace su lista de fuentes cada vez
        os.rmdir(os.environ["MPLCONFIGDIR"])
        datos = QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)
        os.environ["MPLCONFIGDIR"] = str(Path(datos) / "matplotlib")
    app.setWindowIcon(QIcon(str(Path(__file__).with_name("gato.ico"))))

    perfil = QWebEngineProfile("ventana")   # con nombre, recuerda la última estructura entre sesiones
    perfil.downloadRequested.connect(descargar)
    pagina = QWebEnginePage(perfil)
    pagina.settings().setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, True)
    ventana = QWebEngineView()
    ventana.setPage(pagina)
    ventana.setWindowTitle("Schrödinger-Poisson")
    ventana.setHtml(ESPERA)
    ventana.resize(1440, 900)
    ventana.showMaximized()

    solver = Solver()
    solver.listo.connect(lambda puerto: ventana.load(QUrl(f"http://127.0.0.1:{puerto}")))
    solver.fallo.connect(lambda error: ventana.setHtml(ESPERA.replace("Abriendo Schrödinger-Poisson…", error)))
    threading.Thread(target=solver.correr, daemon=True).start()

    codigo = app.exec()
    del ventana, pagina, perfil             # en este orden, para que Chromium alcance a guardar
    os._exit(codigo)                        # sin esperar a un cálculo a medias
