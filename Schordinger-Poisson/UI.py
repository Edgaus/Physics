"""
Interfaz interactiva para el solver Schrödinger-Poisson.

    python UI.py            (abre el navegador en http://localhost:8765)

Usa main.py, Poisson_modified.py, finite_differencess_mod.py, Grid.py, graficas.py
y parameters.py tal cual: aquí solo se arma la entrada, se llama a
main.calculator_Schordinger y se recoge lo que main le pasa a graficas.
La parte visual está en UI.html. No necesita nada fuera de numpy, scipy y matplotlib.
"""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # con matrices de este tamaño, un hilo es más rápido
import matplotlib
matplotlib.use("Agg")                 # main grafica en memoria, sin abrir ventanas
from matplotlib import pyplot as plt
import numpy as np

import main                           # <- el solver, sin modificar
par = main.par

PUERTO = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
MAX_NODOS = 2000
MAX_ITER = 200                        # límite que usa main.py
TOL = 1e-5                            # tolerancia que usa main.py

# ---------------------------------------------------------------------------
# De las capas de la interfaz a los argumentos de calculator_Schordinger
# ---------------------------------------------------------------------------
def diadico(paso):
    """Redondea a múltiplos de 2^-20 Å para que las sumas de la malla sean exactas
    y el último nodo caiga justo en el borde (Grid.Heaviside lo necesita)."""
    return max(round(paso * 2**20), 1) / 2**20


def tramos(t, h):
    """Malla de una capa: paso h cerca de las interfaces, 2.5h y 5h en el interior.
    Así el paso es igual a ambos lados de cada heterointerfaz."""
    if t <= 600:
        partes = [(t, h)]
    elif t <= 1600:
        partes = [(200, h), (t - 400, 2.5*h), (200, h)]
    else:
        partes = [(200, h), (500, 2.5*h), (t - 1400, 5*h), (500, 2.5*h), (200, h)]
    malla = []
    for largo, paso in partes:
        n = max(int(round(largo/paso)), 1)
        malla.append([n, diadico(largo/n)])
    return malla


def armar(datos):
    h, pasos = float(datos["h"]), int(datos["pasos"])
    structure, composition, thickness, Nd, mesh, bordes = [], [], [], [], [], [0.0]
    familias = set()
    if not 0.1 <= h <= 20:
        raise ValueError("El paso de malla debe estar entre 0.1 y 20 Å.")
    if not datos["capas"]:
        raise ValueError("Agrega al menos una capa.")

    for k, c in enumerate(datos["capas"], 1):
        mat, t = c["material"], float(c["espesor"])
        x0, x1 = float(c["x0"]), float(c["x1"])
        if mat not in par.BINARIOS and mat not in par.TERNARIOS:
            raise ValueError(f"Capa {k}: {mat} no está en parameters.py.")
        if not t > 0:
            raise ValueError(f"Capa {k}: el espesor debe ser mayor que cero.")
        if not (0 <= x0 <= 1 and 0 <= x1 <= 1):
            raise ValueError(f"Capa {k}: la composición va de 0 a 1.")
        familias.add(mat in par.Nitruros)

        n = 1
        if mat in par.TERNARIOS and x0 != x1:       # gradiente: escalera de subcapas
            n = max(min(pasos, int(t/h)), 1)
        for i in range(n):
            malla = tramos(t, h) if n == 1 else [[max(int(round(t/n/h)), 1), 0]]
            if n > 1:
                malla[0][1] = diadico(t/n/malla[0][0])
            structure.append(mat)
            composition.append(x0 + (x1 - x0)*(i + 0.5)/n if mat in par.TERNARIOS else 0)
            thickness.append(sum(a*b for a, b in malla))
            Nd.append(float(c["Nd"]))
            mesh += malla
        bordes.append(float(sum(thickness)))

    if len(familias) > 1:
        raise ValueError("No mezcles nitruros con arsenuros: main.py usa un solo band offset.")
    nodos = sum(a for a, _ in mesh)
    if nodos > MAX_NODOS:
        raise ValueError(f"La malla tiene {nodos} nodos (máximo {MAX_NODOS}). Sube el paso de malla.")
    if nodos < 10:
        raise ValueError("La malla tiene muy pocos nodos. Baja el paso de malla.")
    return dict(structure=structure, substrate=datos["sustrato"], composition=composition,
                thickness=thickness, mesh_array=mesh, Nd=Nd, Poisson=bool(datos["poisson"]),
                Phi_B=float(datos["barrera"]) - float(datos["VG"]), T=float(datos["T"])), bordes


# ---------------------------------------------------------------------------
# Observadores: llaman a las funciones originales y guardan lo que pasa por ellas
# ---------------------------------------------------------------------------
schrodinger, poisson, plot_resultados = (
    main.mfd.finite_differences_mod, main.pm.poisson, main.graficas.plot_resultados)
paso = {}          # estado del cálculo en curso
ultimo = {}        # último resultado, para la figura de graficas.py
candado = threading.Lock()


def ver_schrodinger(*args):
    paso["estados"] = schrodinger(*args)
    return paso["estados"]


def ver_poisson(phi, Nd, eps, Mass, Fermi_E, E, psi, *resto):
    if paso["todos"]:                  # todos los estados ocupados; main.py pasa solo 20 (m = 20)
        E, psi = paso["estados"]
        m = max(20, int(np.sum(E < Fermi_E + 0.4)))
        E, psi = E[:m], psi[:, :m]
    delta, n3d = poisson(phi, Nd, eps, Mass, Fermi_E, E, psi, *resto)
    paso["args"] = (phi, Nd, eps, Mass, Fermi_E), E, psi, resto
    paso["delta"].append(float(np.max(np.abs(delta))))
    paso["avisar"](dict(tipo="iteracion", i=len(paso["delta"]), delta=paso["delta"][-1], E0=float(E[0])))
    return delta, n3d


def ver_graficas(x, V_total, values, funct, n3d, Nd_grid, thickness, nombres, archivo=None, **kw):
    paso["salida"] = dict(x=x, V_total=V_total, values=values, funct=funct, n3d=n3d, Nd_grid=Nd_grid, **kw)


main.mfd.finite_differences_mod = ver_schrodinger
main.pm.poisson = ver_poisson
main.graficas.plot_resultados = ver_graficas


def resolver(datos, avisar):
    kw, bordes = armar(datos)
    with candado:
        paso.clear()
        paso.update(delta=[], avisar=avisar, todos=bool(datos["todos"]))
        main.calculator_Schordinger(**kw)
        s, delta = paso["salida"], paso["delta"]
        x, E, psi, n3d = s["x"], s["values"], s["funct"], s["n3d"]
        dx = np.gradient(x)*1e-10
        if not np.all(np.isfinite(s["V_total"])):
            raise ValueError("El cálculo divergió (valores infinitos).")
        convergio = not kw["Poisson"] or delta[-1] <= TOL
        k = min(6, len(E))

        ns_k, faltan = [0.0]*k, False
        if kw["Poisson"] and convergio:
            fijos, Ep, psip, resto = paso["args"]
            for j in range(k):         # población de cada subbanda con el mismo poisson()
                _, nj = poisson(*fijos, Ep[j:j+1], psip[:, j:j+1], *resto)
                ns_k[j] = float(np.sum(nj*dx)/1e4)
            kT = par.kB*kw["T"]
            faltan = len(Ep) < len(E) and E[len(Ep)] < 4*kT

        if not datos.get("barrido"):
            ultimo.clear()
            ultimo.update(s, thickness=np.diff(bordes), nombres=[c["material"] for c in datos["capas"]])

    return dict(
        tipo="resultado", convergio=bool(convergio), iteraciones=len(delta), delta=delta,
        faltan=bool(faltan), bordes=bordes, x=x.tolist(), Ec=s["V_total"].tolist(),
        Ev=(s["V_total"] - s["Eg_grid"]).tolist(), n=(n3d/1e6).tolist(), Nd=s["Nd_grid"].tolist(),
        E=E[:k].tolist(), psi2=[(psi[:, j]**2).tolist() for j in range(k)], ns_k=ns_k,
        ns=float(np.sum(n3d*dx)/1e4), llamada=kw)


def figura():
    """La figura original de graficas.plot_resultados con el último resultado."""
    with candado:
        if not ultimo:
            raise ValueError("Todavía no hay un resultado.")
        a = dict(ultimo)
        a["xmax"] = float(a["x"][-1])
        png = BytesIO()
        plot_resultados(archivo=png, **a)
        plt.close("all")
    return png.getvalue()


# ---------------------------------------------------------------------------
# Servidor local
# ---------------------------------------------------------------------------
class Servidor(BaseHTTPRequestHandler):
    def responder(self, cuerpo, tipo, codigo=200):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta == "/":
            self.responder(Path(__file__).with_name("UI.html").read_bytes(), "text/html; charset=utf-8")
        elif ruta == "/materiales":
            Eg = {m: p["Eg0"] for m, p in par.BINARIOS.items()}
            self.responder(json.dumps(dict(
                nitruros=par.Nitruros, arsenuros=par.Arsenuros, ternarios=par.TERNARIOS, Eg=Eg,
                sustratos=list(par.substrate), max_iter=MAX_ITER, tol=TOL)).encode(), "application/json")
        elif ruta == "/figura":
            try:
                self.responder(figura(), "image/png")
            except Exception as e:
                self.responder(str(e).encode(), "text/plain; charset=utf-8", 400)
        else:
            self.responder(b"", "text/plain", 404)

    def do_POST(self):
        if self.path != "/resolver":
            return self.responder(b"", "text/plain", 404)
        datos = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.end_headers()

        def avisar(mensaje):           # si el navegador cancela, esto falla y el cálculo se detiene
            self.wfile.write(json.dumps(mensaje).encode() + b"\n")
            self.wfile.flush()

        try:
            avisar(resolver(datos, avisar))
        except ConnectionError:
            print("Cálculo cancelado")
        except Exception as e:
            avisar(dict(tipo="error", mensaje=str(e) or type(e).__name__))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Servidor)
    servidor.daemon_threads = True
    print(f"Interfaz en http://localhost:{PUERTO}  (Ctrl+C para cerrar)")
    threading.Timer(0.5, webbrowser.open, [f"http://localhost:{PUERTO}"]).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
