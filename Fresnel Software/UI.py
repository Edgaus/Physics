"""
Ventana nueva de Fresnel.

    python UI.py            (abre su propia ventana, con Edge o Chrome por debajo)

Usa ComplexFresnelMatrix.py y fresnel_engine.py tal cual: aquí se leen los archivos, se
arma la entrada, se llama al ajuste y se calcula qué tan confiable es el resultado.
La parte visual está en UI.html. No necesita nada fuera de numpy y scipy.
Para hacer el .exe: pyinstaller UI.spec
"""
import itertools
import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # con matrices de este tamaño, un hilo es más rápido
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
from scipy.signal import find_peaks

import ComplexFresnelMatrix as cfm
import fresnel_engine as fe

PUERTO = 8766                                        # 8765 es el de Schrödinger-Poisson
EXE = getattr(sys, "frozen", False)
DENTRO = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))    # lo que viaja dentro del .exe
JUNTO = Path(sys.executable if EXE else __file__).resolve().parent          # la carpeta del programa
DATOS = [c for c in dict.fromkeys([JUNTO / "Data", DENTRO / "Data"])]       # la carpeta de junto manda
HC = 1239.841984                                     # eV·nm
TOLERANCIA = 1.10                                    # el rango de un espesor llega hasta un error 10 % mayor


# ---------------------------------------------------------------------------
# Archivos: medidas y tablas de índices
# ---------------------------------------------------------------------------
def leer_columnas(crudo):
    """
    Las dos primeras columnas de un archivo de texto, y cuántas líneas sin números hubo en medio.
    Salta los encabezados y las filas vacías. Acepta tabulador, espacios, punto y coma o coma como
    separador, y coma decimal.
    """
    if crudo[:2] in (b"\xff\xfe", b"\xfe\xff"):
        texto = crudo.decode("utf-16")
    else:
        try:
            texto = crudo.decode("utf-8-sig")
        except UnicodeDecodeError:
            texto = crudo.decode("latin-1")
    lineas = texto.splitlines()
    marcas = [i for i, l in enumerate(lineas, 1) if re.match(r"(<{7}|={7}|>{7})( |$)", l)]
    if len(marcas) >= 3:
        raise ValueError("Tiene dos versiones mezcladas por un conflicto de Git (líneas "
                         + ", ".join(map(str, marcas[:3])) + "). Borra una de las dos y esas tres líneas.")

    filas, raras, pendientes = [], 0, 0
    for linea in lineas:
        linea = linea.strip()
        if not linea or linea[0] == "#":
            continue
        if "\t" in linea or ";" in linea:
            partes = re.split(r"\s*[\t;]\s*", linea)
        elif re.search(r"\s", linea):
            partes = [p.rstrip(",") for p in linea.split()]
        else:
            partes = linea.split(",")
        try:
            filas.append([float(p.replace(",", ".")) for p in partes[:2]] if len(partes) > 1 else [float("x")])
            raras, pendientes = raras + pendientes, 0
        except ValueError:
            pendientes += bool(filas)                # antes de los números es un encabezado
    if len(filas) < 2:
        raise ValueError("No tiene dos columnas de números.")
    return np.array(filas), raras


def ordenar(tabla):
    """Quita los valores que no son números, ordena por la primera columna y promedia las repetidas."""
    tabla = tabla[np.isfinite(tabla).all(axis=1)]
    x, grupo = np.unique(tabla[:, 0], return_inverse=True)
    return x, np.bincount(grupo, tabla[:, 1]) / np.bincount(grupo)


def leer_medida(crudo, nombre):
    tabla, raras = leer_columnas(crudo)
    avisos = []
    if raras:
        avisos.append(dict(texto=f"Salté {raras} líneas sin números en medio de {nombre}."))
    if 0 < np.nanmin(tabla[:, 0]) and np.nanmax(tabla[:, 0]) < 20:
        tabla[:, 0] = HC / tabla[:, 0]
        avisos.append(dict(texto="La primera columna parece energía en eV, así que la pasé a nm."))
    x, y = ordenar(tabla)
    if len(x) < 4:
        raise ValueError("Tiene menos de 4 puntos.")
    if 0 < y.max() <= 1:
        avisos.append(dict(texto="La medida no pasa de 1. Si está en fracción y no en %, pásala a %.", accion="porcentaje"))
    return dict(nombre=nombre, x=x.tolist(), y=y.tolist(), avisos=avisos)


def materiales():
    """Los materiales que tienen tabla de n y de k, con el rango en nm que cubren las dos."""
    lista = {"Air": dict(nombre="Air")}
    for carpeta in reversed(DATOS):
        for archivo in sorted(carpeta.glob("*_n.txt")) if carpeta.is_dir() else []:
            nombre = archivo.name[:-6]
            if (carpeta / f"{nombre}_k.txt").is_file():
                try:
                    bajo, alto = indice(nombre)[2]
                    lista[nombre] = dict(nombre=nombre, desde=float(np.ceil(bajo)), hasta=float(np.floor(alto)))
                except ValueError as e:
                    lista[nombre] = dict(nombre=nombre, error=str(e))
    return sorted(lista.values(), key=lambda m: (m["nombre"] != "Air", m["nombre"].lower()))


def indice(material):
    """n(λ), k(λ) y el rango en nm que cubren las dos tablas del material."""
    if "Air" in material:
        return np.ones_like, np.zeros_like, (0, np.inf)
    carpeta = next((c for c in DATOS if all((c / f"{material}_{l}.txt").is_file() for l in "nk")), None)
    if carpeta is None:
        raise ValueError(f"No hay tablas de n y k para {material} en la carpeta Data.")
    curvas, rangos = [], []
    for letra in "nk":
        archivo = carpeta / f"{material}_{letra}.txt"
        try:
            x, y = ordenar(leer_columnas(archivo.read_bytes())[0])
            # PCHIP nunca se sale de los valores vecinos de la tabla; un spline cúbico sí
            curvas.append(PchipInterpolator(x, y, extrapolate=False))
        except (OSError, ValueError) as e:
            raise ValueError(f"No se pudo leer {archivo.name}: {e}")
        rangos.append((x[0], x[-1]))
    return curvas[0], curvas[1], (max(r[0] for r in rangos), min(r[1] for r in rangos))


# ---------------------------------------------------------------------------
# De la ventana al cálculo
# ---------------------------------------------------------------------------
def recortar(desde, hasta, cobertura):
    """
    Recorta el rango a lo que cubren todas las tablas, para no inventar índices ni datos.
    cobertura: {nombre: (λ mínima, λ máxima)}. Devuelve las λ (nm enteros) y el aviso, si hubo recorte.
    """
    desde, hasta = np.ceil(desde), np.floor(hasta)
    cobertura = {n: (np.ceil(a), np.floor(b)) for n, (a, b) in cobertura.items()}
    cortas = [f"{n} ({a:.0f} a {b:.0f} nm)" for n, (a, b) in cobertura.items() if a > desde or b < hasta]
    a = max([desde] + [c[0] for c in cobertura.values()])
    b = min([hasta] + [c[1] for c in cobertura.values()])
    if b - a < 10:
        raise ValueError(f"No hay datos para calcular de {desde:.0f} a {hasta:.0f} nm. "
                         + (f"Lo que cubre cada tabla: {', '.join(cortas)}." if cortas else "Pon un rango de al menos 10 nm."))
    aviso = f"Calculado solo de {a:.0f} a {b:.0f} nm. No cubren todo el rango: {', '.join(cortas)}." if cortas else ""
    return np.arange(a, b + 1), aviso


class Muestra:
    """Las capas, el ángulo y la polarización que pide la ventana."""

    def __init__(self, datos):
        self.capas, self.polar = datos["capas"], datos["polarizacion"]
        if len(self.capas) < 2:
            raise ValueError("Hacen falta al menos el medio de incidencia y el sustrato.")
        if not 0 <= datos["angulo"] < 90:
            raise ValueError("El ángulo debe estar entre 0 y 90 grados.")
        self.theta = np.radians(datos["angulo"])
        self.nombres = [c["material"] for c in self.capas]
        self.tablas = {m: indice(m) for m in dict.fromkeys(self.nombres)}
        self.espesores = np.array([c["espesor"] for c in self.capas[1:-1]], dtype=float)
        if (self.espesores < 0).any():
            raise ValueError("Los espesores no pueden ser negativos.")

    def rango(self, desde, hasta, medida=None):
        cobertura = {m: t[2] for m, t in self.tablas.items()}
        if medida:
            cobertura[f"tu medida {medida['nombre']}"] = (min(medida["x"]), max(medida["x"]))
        return recortar(desde, hasta, cobertura)

    def indices(self, wave):
        return np.vstack([self.tablas[m][0](wave) - 1j * self.tablas[m][1](wave) for m in self.nombres])

    def curva(self, wave, espesores):
        modelo = cfm.ComplexFresnelMatrix(wave, self.indices(wave), np.asarray(espesores, float), self.theta, self.polar)
        R = np.squeeze(modelo.spectra().spectrum)
        if not np.isfinite(R).all():
            raise ValueError("El cálculo dio valores que no son números. Hay una capa demasiado gruesa para lo que absorbe.")
        return R


def simular(datos):
    muestra = Muestra(datos)
    wave, aviso = muestra.rango(datos["desde"], datos["hasta"])
    R = muestra.curva(wave, muestra.espesores)
    return dict(tipo="simulacion", x=wave.tolist(), y=R.tolist(), avisos=[dict(texto=aviso)] if aviso else [])


# ---------------------------------------------------------------------------
# Ajuste
# ---------------------------------------------------------------------------
class Rapida:
    """
    La misma fórmula de ComplexFresnelMatrix.spectra(), con lo que no depende de los espesores ya
    calculado, porque el ajuste la llama miles de veces. En cada capa se quita el factor
    exp(iβ)/2, que es común a toda la matriz y se cancela en r.
    """

    def __init__(self, wave, n, theta, polar):
        seno = n[0] * np.sin(theta)
        c = np.sqrt(1 - (seno / n) ** 2 + 0j)
        uno = np.ones_like(n[0])
        P = [n / c, (n[0], c[0]), (c[-1], n[-1])]                       # admitancias, entrada y salida
        S = [n * c, (n[0] * c[0], uno), (uno, n[-1] * c[-1])]
        modos = {"S-Polarized": [S], "P-Polarized": [P]}.get(polar, [P, S])
        self.eta = np.stack([m[0][1:-1] for m in modos], axis=1)        # (capas, polarizaciones, λ)
        self.entrada = np.stack([m[1] for m in modos], axis=1)
        self.salida = np.stack([m[2] for m in modos], axis=1)
        self.fase = -4j * np.pi / wave * n[1:-1] * c[1:-1]              # exp(fase·d) = exp(-2iβ)

    def __call__(self, d):
        a, b = self.salida
        for j in range(len(d) - 1, -1, -1):
            q = np.exp(self.fase[j] * d[j])
            suma, resta = 1 + q, 1 - q
            a, b = suma * a + resta * b / self.eta[j], resta * self.eta[j] * a + suma * b
        a, b = self.entrada[0] * a, self.entrada[1] * b
        r = (a - b) / (a + b)
        return 100 * (r.real ** 2 + r.imag ** 2).mean(axis=0)


class Ajuste(fe.FresnelOptimizer):
    """El ajuste de fresnel_engine.py, con avance, cancelación, capas de espesor fijo y confiabilidad."""

    def __init__(self, muestra, wave, medida, opciones, avisar):
        limites = np.array([c["limite"] for c in muestra.capas[1:-1]], dtype=float)
        if (limites < 0).any():
            raise ValueError("Los límites no pueden ser negativos.")
        self.todos = muestra.espesores.copy()
        self.libres = np.flatnonzero(limites > 0)               # con límite 0 la capa se queda fija
        self.avisar, self.siguiente, self.inicio = avisar, 0, time.monotonic()
        self.pruebas, self.mejor = 0, (np.inf, None)
        n = muestra.indices(wave)
        self.rapida = Rapida(wave, n, muestra.theta, muestra.polar)
        d = self.todos[self.libres]
        super().__init__([wave[0], wave[-1]], medida["x"], medida["y"], {
            "index_refr": n, "thick_guess": d, "theta": muestra.theta, "polar": muestra.polar,
            "bounds": [(max(0, v - l), v + l) for v, l in zip(d, limites[self.libres])],
            "amp_limit": opciones["amplitud"]}, opciones["modo"], opciones["metodo"])
        if not self.bounds:
            raise ValueError("No hay nada que ajustar. Pon un límite mayor que 0 en alguna capa.")
        medio = np.ones(len(wave)) @ wave / len(wave)
        coseno = np.sqrt(1 - (n[0].mean().real * np.sin(muestra.theta) / n[1:-1].mean(axis=1).real) ** 2)
        self.franja = medio / (2 * n[1:-1].mean(axis=1).real * coseno)      # espesor que recorre una franja

    # ---- lo que usa fresnel_engine ----
    def completos(self, libres):
        d = self.todos.copy()
        d[self.libres] = libres
        return d

    def _run_physics_model(self, libres):
        modelo = cfm.ComplexFresnelMatrix(self.sim_wave, self.index_matrix, self.completos(libres), self.theta, self.polar)
        modelo.spectrum = self.rapida(modelo.thickness)
        return modelo

    def target_function_residuals(self, p):
        r = super().target_function_residuals(p)
        self.pruebas += 1
        costo = r @ r
        if costo < self.mejor[0]:
            self.mejor = (costo, np.array(p))
        if time.monotonic() > self.siguiente:
            self.siguiente = time.monotonic() + 0.25
            self.avisar(dict(tipo="avance", pruebas=self.pruebas, segundos=time.monotonic() - self.inicio,
                             desde=float(self.sim_wave[0]), **self.resumen(self.mejor[1])))
        return r

    # ---- resultado ----
    def curva(self, p):
        d, amplitud = self._split_params(p)
        return amplitud * self.rapida(self.completos(d))

    def resumen(self, p):
        d, amplitud = self._split_params(p)
        y = self.curva(p)
        return dict(espesores=self.completos(d).tolist(), amplitud=float(amplitud), y=y.tolist(),
                    error=float(np.sqrt(np.mean((y - self.exp_y_aligned) ** 2))))

    # ---- confiabilidad ----
    def residuo(self, p):
        """El del modo elegido. En hybrid, sin el castigo por el número de picos, que da saltos."""
        modo, self.target = self.target, "absolute" if self.target == "hybrid" else self.target
        try:
            return fe.FresnelOptimizer.target_function_residuals(self, p)
        finally:
            self.target = modo

    def costo(self, p):
        r = self.residuo(p)
        return r @ r

    def bajar(self, p, cotas, fijo=None):
        """Baja hasta el mínimo más cercano, si acaso con un parámetro fijo. Devuelve (costo, parámetros)."""
        mueve = [i for i in range(len(p)) if i != fijo]
        if not mueve:
            return self.costo(p), p
        abajo, arriba = np.array(cotas, dtype=float).T[:, mueve]
        completo = p.copy()

        def f(q):
            completo[mueve] = q
            return self.residuo(completo)

        margen = 1e-9 * np.minimum(arriba - abajo, 1e3)
        s = least_squares(f, np.clip(p[mueve], abajo + margen, arriba - margen), bounds=(abajo, arriba),
                          x_scale=np.where(np.array(mueve) < len(self.libres), 10.0, 0.1), max_nfev=25)
        completo[mueve] = s.x
        return 2 * s.cost, completo

    def orilla(self, i, lado, p0, costo0):
        """Hasta dónde puede ir el espesor i antes de que el error pase de la tolerancia. (valor, ¿lo cortó el límite?)"""
        tope, meta = self.bounds[i][lado > 0], costo0 * (TOLERANCIA ** 2 - 1)
        paso, p, dentro = 2.0, p0, p0[i]
        for _ in range(12):
            q = p.copy()
            q[i] = p0[i] + lado * paso
            fuera = lado * (q[i] - tope) >= 0
            if fuera:
                q[i], paso = tope, abs(tope - p0[i])
            if paso == 0:
                return tope, True
            costo, q = self.bajar(q, self.bounds, fijo=i)
            sobra = max(costo - costo0, 1e-12 * costo0 + 1e-15)
            if sobra <= meta:
                p, dentro = q, q[i]
                if fuera:
                    return tope, True
            nuevo = paso * np.clip(np.sqrt(meta / sobra), 0.3, 3)       # cerca del mínimo el costo es una parábola
            if abs(nuevo - paso) < 0.05:
                return p0[i] + lado * nuevo, False
            paso = nuevo
        return dentro, False

    def otras(self, p0):
        """Otras soluciones: se cambia el orden de la franja en una o varias capas y se baja desde ahí."""
        L = len(self.libres)
        if L <= 3:
            saltos = [s for s in itertools.product((-1, 0, 1), repeat=L) if any(s)]
        else:                                                            # con más capas, de una en una y por pares
            uno = np.eye(L, dtype=int)
            saltos = [a * uno[i] for i in range(L) for a in (-1, 1)]
            saltos += [a * uno[i] + b * uno[j] for i, j in itertools.combinations(range(L), 2) for a in (-1, 1) for b in (-1, 1)]
        abiertas = [(0, np.inf)] * L + self.bounds[L:]
        lista = []
        for s in saltos:
            q = p0.copy()
            q[:L] += np.array(s) * self.franja[self.libres]
            if (q[:L] < 0).any():
                continue
            q = self.bajar(q, abiertas)[1]
            if all(np.abs(q[:L] - o[:L]).max() > 5 for o in lista + [p0]):
                lista.append(q)
        return lista

    def dentro(self, q):
        return all(a <= v <= b for v, (a, b) in zip(q[:len(self.libres)], self.bounds))

    def confiabilidad(self):
        """
        Rango de cada espesor (el error sube 10 % como mucho, reajustando lo demás) y la siguiente
        solución posible. Si hay una mejor dentro de los límites, la búsqueda global se queda con ella.
        """
        L, cambio = len(self.libres), False
        if self.target.startswith("extrema") or not L:
            return dict(rangos=None, otra=None, cambio=False)

        def completo(q):                                  # el costo que usa el modo elegido, con todo y castigo
            r = fe.FresnelOptimizer.target_function_residuals(self, q)
            return r @ r

        p = np.array(self.best_params, dtype=float)
        _, q = self.bajar(p, self.bounds)
        if completo(q) < completo(p):
            p = q
        otras = self.otras(p)
        if self.method_fit == "differential_evolution":
            mejor = min(filter(self.dentro, otras), key=completo, default=None)
            if mejor is not None and completo(mejor) < 0.98 * completo(p):
                otras = [o for o in otras if o is not mejor] + [p]
                p, cambio = mejor, True
        self.best_params = p

        costo = self.costo(p)
        rangos = [None] * len(self.todos)
        for i in range(L):
            (a, ta), (b, tb) = self.orilla(i, -1, p, costo), self.orilla(i, 1, p, costo)
            rangos[self.libres[i]] = dict(desde=float(a), hasta=float(b), topeAbajo=bool(ta), topeArriba=bool(tb))
        otra = None
        if otras:
            q = min(otras, key=self.costo)
            otra = self.resumen(q)
            del otra["y"]
            otra.update(dentro=self.dentro(q), mejor=bool(self.costo(q) < 0.98 * costo),
                        picos=[len(find_peaks(c)[0]) for c in (self.curva(q), self.exp_y_aligned)])
        return dict(rangos=rangos, otra=otra, cambio=cambio)

    def al_limite(self):
        """Qué parámetros terminaron pegados a su límite: ahí se detuvo la búsqueda, no es un resultado."""
        return [bool(b > a and min(v - a, b - v) <= 0.01 * (b - a)) for v, (a, b) in zip(self.best_params, self.bounds)]


def ajustar(datos, avisar):
    opciones, medida = datos["ajuste"], datos["medida"]
    muestra = Muestra(datos)
    if not 0 <= opciones["amplitud"] <= 0.5:
        raise ValueError("El límite de amplitud debe estar entre 0 y 0.5.")
    wave, recorte = muestra.rango(opciones["desde"], opciones["hasta"], medida)
    a = Ajuste(muestra, wave, medida, opciones, avisar)
    a.fit()
    avisar(dict(tipo="ajuste", x=wave.tolist(), **a.resumen(a.best_params)))
    confianza = a.confiabilidad()

    r = a.resumen(a.best_params)
    d, amplitud = np.array(r["espesores"]), r["amplitud"]
    limite, avisos = a.al_limite(), []
    varia = r["error"] / max(np.std(a.exp_y_aligned), 1e-9)
    if varia > 0.75:
        avisos.append(f"El modelo no reproduce esta medida: el error es {100 * varia:.0f} % de lo que varía la curva. No te fíes de estos espesores.")
    for i, pegado in zip(a.libres, limite):
        if pegado:
            avisos.append(f"El espesor de {muestra.nombres[i + 1]} quedó en su límite ({d[i]:.1f} nm). Amplía ese límite y vuelve a ajustar.")
    if a.fit_amplitude and limite[-1]:
        avisos.append(f"La amplitud quedó en su límite ({amplitud:.3f}). La altura de la curva no cuadra con el modelo: "
                      "revisa la referencia con la que se midió, los índices o las capas.")
    elif abs(amplitud - 1) > 0.1:
        avisos.append(f"La curva medida es {100 * abs(amplitud - 1):.0f} % más {'baja' if amplitud < 1 else 'alta'} que el modelo. "
                      "Revisa la referencia con la que se midió.")
    otra = confianza["otra"]
    if otra:
        otra["avisada"] = otra["mejor"] or otra["error"] < TOLERANCIA * r["error"]
    if otra and otra["avisada"]:
        capas = [f"{muestra.nombres[i + 1]} {otra['espesores'][i]:.0f}" for i in a.libres]
        capas = " y ".join(filter(None, [", ".join(capas[:-1]), capas[-1]]))
        avisos.append(f"Hay otra solución que ajusta {'mejor' if otra['mejor'] else 'casi igual'}"
                      + ("" if otra["dentro"] else ", fuera de tus límites") + f": {capas} nm, con error {otra['error']:.2f} %R."
                      + (f" hybrid la descarta porque tiene {otra['picos'][0]} picos y tu medida {otra['picos'][1]}. Si tu medida tiene ruido, usa absolute."
                         if otra["mejor"] and otra["dentro"] and opciones["modo"] == "hybrid" else ""))
    if confianza["cambio"]:
        avisos.append("La primera búsqueda se quedó en una solución peor. Esta es la mejor que hay dentro de tus límites.")
    if recorte:
        avisos.append(recorte)

    # La curva que se muestra sale de ComplexFresnelMatrix y cubre también el rango de la simulación
    desde, hasta = min(datos["desde"], opciones["desde"]), max(datos["hasta"], opciones["hasta"])
    todo, _ = muestra.rango(desde, hasta)
    return dict(tipo="resultado", x=todo.tolist(), y=(amplitud * muestra.curva(todo, d)).tolist(),
                espesores=d.tolist(), amplitud=amplitud if a.fit_amplitude else None, error=r["error"],
                desde=float(wave[0]), hasta=float(wave[-1]), segundos=time.monotonic() - a.inicio,
                rangos=confianza["rangos"], otra=confianza["otra"], avisos=[dict(texto=t) for t in avisos])


# ---------------------------------------------------------------------------
# Servidor local
# ---------------------------------------------------------------------------
class Servidor(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"     # en Windows dejaría que dos programas usaran el mismo puerto
    conexiones, visto, cerrada = 0, None, False

    def vigilar(self):
        """Termina el programa cuando se cierra la ventana."""
        inicio = time.monotonic()
        while True:
            time.sleep(0.5)
            ahora = time.monotonic()
            if self.conexiones:
                continue
            if self.visto is None:                                  # la ventana nunca llegó a abrir
                fin = ahora - inicio > 180
            else:                                                   # sin aviso de cierre puede ser una pestaña dormida
                fin = ahora - self.visto > (4 if self.cerrada else 1800)
            if fin:
                self.shutdown()
                return


class Peticion(BaseHTTPRequestHandler):
    def responder(self, cuerpo, tipo="application/json", codigo=200):
        if not isinstance(cuerpo, bytes):
            cuerpo = json.dumps(cuerpo).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta == "/":
            self.responder((DENTRO / "UI.html").read_bytes(), "text/html; charset=utf-8")
        elif ruta == "/oco.ico":
            self.responder((DENTRO / "oco.ico").read_bytes(), "image/x-icon")
        elif ruta == "/materiales":
            self.responder(materiales())
        elif ruta == "/vivo":
            self.vivo()
        else:
            self.responder(b"", "text/plain", 404)

    def vivo(self):
        """Una conexión abierta mientras exista la ventana, para saber cuándo se cerró."""
        s = self.server
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        s.conexiones, s.cerrada = s.conexiones + 1, False
        try:
            while True:
                self.wfile.write(b": aqui\n\n")
                time.sleep(1)
        except OSError:
            pass
        finally:
            s.conexiones, s.visto = s.conexiones - 1, time.monotonic()

    def do_POST(self):
        cuerpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path == "/cerrar":
            self.server.cerrada = True
            return self.responder({})
        try:
            if self.path == "/medida":
                return self.responder(leer_medida(cuerpo, unquote(self.headers.get("X-Nombre", "medida"))))
            if self.path == "/simular":
                return self.responder(simular(json.loads(cuerpo)))
        except Exception as e:
            return self.responder(dict(tipo="error", mensaje=str(e) or type(e).__name__), codigo=400)
        if self.path != "/ajustar":
            return self.responder(b"", "text/plain", 404)

        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.end_headers()

        def avisar(mensaje):                  # si la ventana cancela, esto falla y el ajuste se detiene
            self.wfile.write(json.dumps(mensaje).encode() + b"\n")

        try:
            avisar(ajustar(json.loads(cuerpo), avisar))
        except ConnectionError:
            pass
        except Exception as e:
            avisar(dict(tipo="error", mensaje=str(e) or type(e).__name__))

    def log_message(self, *args):
        pass


# ---------------------------------------------------------------------------
# Ventana
# ---------------------------------------------------------------------------
def navegadores():
    """Edge y Chrome, que pueden abrir una página como ventana suelta. Primero el que usas siempre."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice") as k:
            de_siempre = winreg.QueryValueEx(k, "ProgId")[0]
    except OSError:
        de_siempre = ""
    for nombre in ("chrome.exe", "msedge.exe") if "Chrome" in de_siempre else ("msedge.exe", "chrome.exe"):
        for raiz in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                ruta = winreg.QueryValue(raiz, rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{nombre}")
            except OSError:
                continue
            if os.path.isfile(ruta.strip('"')):
                yield ruta.strip('"')


def abrir(url):
    if os.name == "nt":
        import ctypes
        if EXE:
            ctypes.windll.kernel32.SetDllDirectoryW(None)     # que el navegador no herede las librerías del .exe
        for programa in navegadores():
            try:
                subprocess.Popen([programa, f"--app={url}", "--window-size=1366,820"], cwd=Path.home())
                return
            except OSError:
                pass
    webbrowser.open(url)


def main():
    try:
        servidor = Servidor(("127.0.0.1", PUERTO), Peticion)
    except OSError:                           # el puerto está ocupado, por ejemplo por otra ventana de Fresnel
        servidor = Servidor(("127.0.0.1", 0), Peticion)
    url = f"http://127.0.0.1:{servidor.server_address[1]}/"
    if sys.stdout:
        print(f"Fresnel en {url}  (se cierra al cerrar la ventana)", flush=True)
    threading.Thread(target=servidor.vigilar, daemon=True).start()
    if "--sin-ventana" not in sys.argv:
        threading.Thread(target=abrir, args=(url,), daemon=True).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        if not (EXE and os.name == "nt"):
            raise
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, f"No se pudo abrir Fresnel:\n\n{e}", "Fresnel", 0x10)
