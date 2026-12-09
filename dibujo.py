"""
Funciones de dibujo del Arquitecto en la nube: convierten datos en imágenes PNG con Matplotlib.

Regla de diseño de la app: Gemini describe y la app dibuja.
"""
import tempfile
import textwrap

import matplotlib
matplotlib.use("Agg")                 # dibuja sin pantalla (servidor)
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch

from catalogo import CAPAS, CATEGORIAS
from reglas import nombre_servicio


def _guardar(fig):
    """Guarda la figura en un PNG temporal y devuelve su ruta."""
    archivo = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    fig.savefig(archivo.name, dpi=150, bbox_inches="tight", pad_inches=0.4)   # margen para la etiqueta de Gradio
    plt.close(fig)
    return archivo.name


def _niveles(nombres, flechas):
    """Ubica cada componente en una columna: los que no reciben flechas van a la izquierda."""
    nivel = {n: 0 for n in nombres}
    for _ in range(len(nombres)):              # repetir basta para recorrer cadenas largas
        for origen, destino, _accion in flechas:
            if nivel[destino] < nivel[origen] + 1 <= len(nombres):
                nivel[destino] = nivel[origen] + 1
    # Un componente que solo envía flechas se acerca a sus destinos (evita flechas largas que cruzan)
    reciben = {d for _o, d, _a in flechas}
    for n in nombres:
        destinos = [nivel[d] for o, d, _a in flechas if o == n]
        if n not in reciben and destinos:
            nivel[n] = max(min(destinos) - 1, 0)
    return nivel


def diagrama_arquitectura(titulo, componentes, flechas, nube="Google Cloud"):
    """
    Dibuja la arquitectura de izquierda a derecha. Cada caja lleva el nombre del componente y,
    debajo, el servicio de la nube elegida. El color indica la capa (cómputo, datos, IA…).
    """
    nombres = [c["nombre"] for c in componentes]
    categoria = {c["nombre"]: c["categoria"] for c in componentes}
    nivel = _niveles(nombres, flechas)
    columnas = {}
    for n in nombres:
        columnas.setdefault(nivel[n], []).append(n)
    ancho, alto = 2.9, 1.15
    paso_x, paso_y = 4.4, alto + 0.7
    filas = max(len(v) for v in columnas.values())
    posicion = {}
    for col, grupo in columnas.items():
        desfase = (filas - len(grupo)) * paso_y / 2           # centra las columnas cortas
        for fila, n in enumerate(grupo):
            posicion[n] = (col * paso_x, -(fila * paso_y) - desfase)

    fig, ax = plt.subplots(figsize=(max(len(columnas) * 3.6, 8), filas * 1.5 + 2.0))
    for n in nombres:
        x, y = posicion[n]
        capa = CATEGORIAS[categoria[n]]["capa"]
        ax.add_patch(FancyBboxPatch((x, y - alto / 2), ancho, alto, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=CAPAS[capa], ec="white", lw=1.5))
        ax.text(x + ancho / 2, y + 0.2, "\n".join(textwrap.wrap(n, 20)[:2]), ha="center", va="center",
                color="white", fontsize=9.5, fontweight="bold")
        if categoria[n] != "Externo":
            servicio = "\n".join(textwrap.wrap(nombre_servicio(categoria[n], nube, corto=True), 26)[:2])
            ax.text(x + ancho / 2, y - 0.3, servicio, ha="center", va="center", color="white", fontsize=7.8,
                    style="italic")
    for origen, destino, accion in flechas:
        (x1, y1), (x2, y2) = posicion[origen], posicion[destino]
        if x2 > x1:                                     # flecha hacia la derecha
            inicio, fin, curva = (x1 + ancho, y1), (x2, y2), 0.0
        elif x2 < x1:                                   # flecha de regreso (hacia la izquierda)
            inicio, fin, curva = (x1, y1), (x2 + ancho, y2), 0.25
        else:                                           # misma columna: flecha curva por el lado
            inicio, fin, curva = (x1 + ancho, y1), (x2 + ancho, y2), -0.5
        ax.annotate("", xy=fin, xytext=inicio,
                    arrowprops=dict(arrowstyle="-|>", color="#C8443F", lw=1.5,
                                    connectionstyle=f"arc3,rad={curva}"))
        if accion:
            ax.text((inicio[0] + fin[0]) / 2, (inicio[1] + fin[1]) / 2 + 0.1,
                    textwrap.shorten(accion, 22, placeholder="…"), ha="center", va="bottom", fontsize=7.5,
                    color="#5A2A27", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.9))
    xs = [p[0] for p in posicion.values()]
    ys = [p[1] for p in posicion.values()]
    ax.set_xlim(min(xs) - 0.4, max(xs) + ancho + 0.9)
    ax.set_ylim(min(ys) - alto, max(ys) + alto + 0.5)
    capas = [c for c in CAPAS if c in {CATEGORIAS[categoria[n]]["capa"] for n in nombres}]
    ax.legend(handles=[Patch(color=CAPAS[c], label=c) for c in capas], loc="upper center",
              bbox_to_anchor=(0.5, 0.0), ncol=len(capas), frameon=False, fontsize=8.5)
    ax.set_title(f"{textwrap.shorten(titulo, 70, placeholder='…')} · {nube}", fontsize=12, fontweight="bold",
                 loc="left")
    ax.axis("off")
    return _guardar(fig)


def grafico_practicas(revision):
    """Barra por pilar con las prácticas que se cumplen (verde) y las que faltan (rojo)."""
    pilares = list(dict.fromkeys(r["pilar"] for r in revision))
    cumple = [sum(r["cumple"] for r in revision if r["pilar"] == p) for p in pilares]
    total = [sum(1 for r in revision if r["pilar"] == p) for p in pilares]
    fig, ax = plt.subplots(figsize=(7.5, 2.8))
    ax.barh(pilares, cumple, color="#2E8B57", label="Se cumple")
    ax.barh(pilares, [t - c for t, c in zip(total, cumple)], left=cumple, color="#C8443F", label="Falta")
    for i, (c, t) in enumerate(zip(cumple, total)):
        ax.text(t + 0.05, i, f"{c} de {t}", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, max(total) + 0.8)
    ax.set_xticks([])
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.set_title(f"Buenas prácticas: {sum(cumple)} de {sum(total)}", fontsize=11, fontweight="bold", loc="left")
    for lado in ("top", "right", "bottom"):
        ax.spines[lado].set_visible(False)
    return _guardar(fig)
