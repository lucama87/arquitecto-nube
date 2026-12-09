"""
Reglas fijas del Arquitecto en la nube: no usan IA, no gastan cuota y siempre dan el mismo resultado.

- ocultar_datos: tapa correos, números largos y claves antes de enviar un texto a Gemini.
- reconocer_servicio: encuentra la categoría de un servicio escrito en cualquier nube.
- limpiar_arquitectura: revisa la arquitectura que propone Gemini (categorías y flechas).
- leer_plantilla, plantilla_parecida: arquitecturas de referencia del catálogo.
- revisar_practicas, puntaje, tabla_practicas: las 8 buenas prácticas.
- tabla_multinube, tabla_cobro, revisar_lista: tablas GCP / AWS / Azure.
"""
import re
import unicodedata

import pandas as pd

from catalogo import CATEGORIAS, NUBES, PLANTILLAS, PRACTICAS

CLAVE_NUBE = {"Google Cloud": "gcp", "AWS": "aws", "Azure": "azure"}

# ---------- Utilidades ----------

_PATRONES_PRIVADOS = [
    re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),                                    # correos electrónicos
    re.compile(r"\b(?:AIza[\w-]{20,}|hf_\w{20,}|ghp_\w{20,}|sk-[\w-]{20,})"),   # claves conocidas
    re.compile(r"\b\d[\d .-]{6,}\d\b"),                                          # cédulas, teléfonos y cuentas
]


def ocultar_datos(texto):
    """Reemplaza datos personales y claves por *** y dice cuántos encontró."""
    total = 0
    for patron in _PATRONES_PRIVADOS:
        texto, n = patron.subn("***", texto)
        total += n
    return texto, total


def _normalizar(texto):
    """Minúsculas, sin tildes y sin espacios de más, para comparar nombres."""
    sin_tildes = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", sin_tildes.lower()).strip()


def a_markdown(tabla):
    """Convierte la tabla en texto Markdown, que Gradio muestra con columnas ajustadas a la página."""
    filas = ["| " + " | ".join(tabla.columns) + " |", "|" + "---|" * len(tabla.columns)]
    filas += ["| " + " | ".join(str(v) for v in fila) + " |" for fila in tabla.itertuples(index=False)]
    return "\n".join(filas)


def nombre_servicio(categoria, nube, corto=False):
    """Nombre del servicio de una categoría en una nube; corto=True quita lo que va entre paréntesis."""
    nombre = CATEGORIAS[categoria][CLAVE_NUBE[nube]]
    return re.sub(r"\s*\(.*?\)", "", nombre).strip() if corto else nombre


# ---------- Reconocer servicios ----------

def _nombres_conocidos():
    """Lista de (nombre normalizado, categoría) con los nombres de las tres nubes y los alias."""
    nombres = []
    for categoria, datos in CATEGORIAS.items():
        if categoria == "Externo":
            continue
        candidatos = [categoria] + datos["alias"]
        for clave in ("gcp", "aws", "azure"):
            texto = datos[clave]
            candidatos += [texto, re.sub(r"\s*\(.*?\)", "", texto)]
            candidatos += re.findall(r"\(([^)]*)\)", texto)              # lo que va entre paréntesis
            candidatos += [p for p in re.split(r" / | y ", texto) if p]   # "Amazon SNS y Amazon SQS"
        for c in candidatos:
            n = _normalizar(c.replace("antes ", ""))
            if len(n) >= 2:
                nombres.append((n, categoria))
    return nombres


_CONOCIDOS = _nombres_conocidos()


def reconocer_servicio(texto):
    """Devuelve la categoría de un servicio escrito en cualquier nube, o None si no lo reconoce."""
    buscado = _normalizar(texto)
    if len(buscado) < 2:
        return None
    mejor, puntos_mejor = None, 0
    for nombre, categoria in _CONOCIDOS:
        if nombre == buscado:
            puntos = 1000                                    # coincidencia exacta
        elif re.search(rf"\b{re.escape(nombre)}\b", buscado):
            puntos = 100 + len(nombre)                       # el nombre conocido está dentro del texto
        elif len(buscado) >= 3 and re.search(rf"\b{re.escape(buscado)}\b", nombre):
            puntos = 50 - abs(len(nombre) - len(buscado))   # el texto es parte de un nombre conocido
        else:
            continue
        if puntos > puntos_mejor:
            mejor, puntos_mejor = categoria, puntos
    return mejor


def revisar_lista(texto):
    """
    Recibe servicios escritos uno por línea, de cualquier nube.
    Devuelve (tabla de reconocidos, lista de no reconocidos, categorías encontradas).
    """
    filas, no_reconocidos, categorias = [], [], []
    for linea in (texto or "").splitlines():
        servicio = linea.strip(" -•*\t")
        if not servicio:
            continue
        categoria = reconocer_servicio(servicio)
        if categoria is None:
            no_reconocidos.append(servicio)
            continue
        if categoria not in categorias:
            categorias.append(categoria)
        datos = CATEGORIAS[categoria]
        filas.append([servicio, categoria, datos["gcp"], datos["aws"], datos["azure"]])
    tabla = pd.DataFrame(filas, columns=["Escrito", "Categoría", "Google Cloud", "AWS", "Azure"])
    return tabla, no_reconocidos, categorias


# ---------- Arquitecturas ----------

def _categoria_de(texto):
    """Acepta la categoría exacta, sin importar tildes y mayúsculas, o el nombre de un servicio."""
    for categoria in CATEGORIAS:
        if _normalizar(categoria) == _normalizar(texto):
            return categoria
    return reconocer_servicio(texto)


def limpiar_arquitectura(componentes, conexiones, maximo=10):
    """
    Revisa la arquitectura que propone Gemini. Corrige categorías que no existen, deja como máximo
    10 componentes sin repetir y descarta flechas entre componentes que no existen.
    Devuelve (componentes, flechas, notas con lo que se corrigió).
    """
    notas, limpios = [], []
    for c in componentes:
        nombre = (c.get("nombre") or "").strip()[:40]
        if not nombre or nombre.lower() in [x["nombre"].lower() for x in limpios]:
            continue
        categoria = _categoria_de(c.get("categoria", "")) or _categoria_de(nombre)
        if categoria is None:
            notas.append(f"«{nombre}»: la categoría «{c.get('categoria', '')}» no está en el catálogo; "
                         "se dejó como Externo.")
            categoria = "Externo"
        elif _normalizar(categoria) != _normalizar(c.get("categoria", "")):
            notas.append(f"«{nombre}»: la categoría «{c.get('categoria', '')}» se cambió por «{categoria}».")
        limpios.append({"nombre": nombre, "categoria": categoria, "funcion": (c.get("funcion") or "").strip()})
    if len(limpios) > maximo:
        notas.append(f"Se dejaron los primeros {maximo} componentes de {len(limpios)}.")
        limpios = limpios[:maximo]
    por_minuscula = {x["nombre"].lower(): x["nombre"] for x in limpios}
    flechas = []
    for c in conexiones:
        origen = por_minuscula.get((c.get("origen") or "").strip().lower())
        destino = por_minuscula.get((c.get("destino") or "").strip().lower())
        if origen and destino and origen != destino:
            flechas.append((origen, destino, (c.get("accion") or "").strip()[:30]))
        else:
            notas.append(f"Se descartó la flecha «{c.get('origen', '')} → {c.get('destino', '')}»: "
                         "uno de sus extremos no está en la lista de componentes.")
    return limpios, flechas[:12], notas


_LINEA = re.compile(r"^(.+?) \[(.+?)\] > (.+?) \[(.+?)\] : (.+)$")


def leer_plantilla(nombre):
    """Convierte las líneas de una plantilla en (componentes, flechas)."""
    componentes, flechas = [], []
    for linea in PLANTILLAS[nombre]["flechas"]:
        origen, cat_o, destino, cat_d, accion = _LINEA.match(linea).groups()
        for n, cat in ((origen, cat_o), (destino, cat_d)):
            if n not in [c["nombre"] for c in componentes]:
                componentes.append({"nombre": n, "categoria": cat, "funcion": ""})
        flechas.append((origen, destino, accion))
    return componentes, flechas


_PISTAS = {
    "Tiempo real con sensores": ["sensor", "tiempo real", "iot", "streaming", "lectura", "dispositivo"],
    "Asistente con IA generativa (RAG)": ["pdf", "documento", "pregunta", "chat", "asistente", "rag", "reglamento"],
    "Modelo de ML en producción": ["modelo", "prediccion", "predice", "machine learning", "entrena", "clasifica"],
    "Analítica por lotes": ["csv", "tablero", "reporte", "ventas", "lotes", "cada noche", "dashboard"],
}


def plantilla_parecida(texto):
    """Elige la plantilla con más palabras en común con la descripción (sin IA)."""
    t = _normalizar(texto)
    puntos = {p: sum(1 for palabra in pistas if palabra in t) for p, pistas in _PISTAS.items()}
    mejor = max(puntos, key=puntos.get)
    return mejor if puntos[mejor] > 0 else "Web o API con contenedores"


# ---------- Buenas prácticas ----------

def revisar_practicas(categorias):
    """Revisa las 8 buenas prácticas según las categorías que tiene la arquitectura."""
    presentes = set(categorias)
    return [{"pilar": pilar, "practica": practica, "cumple": bool(presentes & set(cumplen)),
             "sugerencia": sugerencia} for pilar, practica, cumplen, sugerencia in PRACTICAS]


def puntaje(revision):
    return f"{sum(r['cumple'] for r in revision)} de {len(revision)}"


def tabla_practicas(revision):
    """Tabla Markdown con un ✅ o un ❌ por práctica y qué agregar cuando falta."""
    filas = [[("✅" if r["cumple"] else "❌"), r["pilar"], r["practica"], "" if r["cumple"] else r["sugerencia"]]
             for r in revision]
    return a_markdown(pd.DataFrame(filas, columns=["", "Pilar", "Buena práctica", "Qué agregar"]))


# ---------- Tablas ----------

def tabla_multinube(componentes):
    """Equivalentes en las tres nubes de cada componente (los externos no aparecen)."""
    filas = [[c["nombre"], c["categoria"]] + [CATEGORIAS[c["categoria"]][CLAVE_NUBE[n]] for n in NUBES]
             for c in componentes if c["categoria"] != "Externo"]
    return pd.DataFrame(filas, columns=["Componente", "Categoría"] + NUBES)


def tabla_cobro(componentes, nube="Google Cloud"):
    """Cómo cobra cada servicio (sin precios: cambian con frecuencia y dependen de la región)."""
    filas = [[c["nombre"], nombre_servicio(c["categoria"], nube), CATEGORIAS[c["categoria"]]["cobro"]]
             for c in componentes if c["categoria"] != "Externo"]
    return pd.DataFrame(filas, columns=["Componente", f"Servicio en {nube}", "Cómo cobra"])
