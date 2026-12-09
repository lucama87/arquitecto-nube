"""
Servicios del Arquitecto en la nube y sus pestañas.

- Diseñar:    Gemini propone una arquitectura; las reglas la revisan y la app la dibuja en cada nube.
- Plantillas: 6 arquitecturas de referencia del catálogo (sin IA).
- Revisar:    revisa una lista de servicios de cualquier nube con las 8 buenas prácticas (sin IA).
- Preguntar:  chat sobre la arquitectura diseñada, con un máximo de preguntas por diseño.
"""
import json

import gradio as gr
from google.genai import types

import dibujo
import gemini_cliente as gc
import reglas
from catalogo import CASOS, CATEGORIAS, NUBES, PLANTILLAS
from esquemas import Arquitectura

LIMITE_CHAT = 10            # preguntas por arquitectura en el chat

REGLAS_COMUNES = (
    "Escribe en español, con frases cortas y en un tono respetuoso que trate al estudiante de usted. "
    "El público son estudiantes de pregrado con bases de programación pero sin experiencia en infraestructura. "
    "Usa Google Cloud como plataforma principal. Usa solo nombres oficiales y vigentes de los servicios; "
    "si no estás seguro de un nombre o de un dato actual, dilo. No inventes precios ni cifras de costo."
)

INSTRUCCIONES_DISENO = (
    "Eres un arquitecto de soluciones en la nube que enseña en un curso universitario. Diseña la arquitectura "
    "más sencilla que resuelva el proyecto descrito, con servicios gestionados y sin componentes de sobra. "
    "Considera la seguridad (claves y permisos), la operación (monitoreo y despliegue) y el costo. "
    "Cada componente debe tener como categoría exactamente una de esta lista: "
    + "; ".join(CATEGORIAS) + ". Usa la categoría Externo para personas, dispositivos, archivos de origen o "
    "sistemas fuera de la nube. Las conexiones solo pueden unir componentes de la lista, con sus nombres exactos. "
    + REGLAS_COMUNES
)

INSTRUCCIONES_CHAT = (
    "Eres el arquitecto de soluciones del curso Computación en la Nube. Responde la pregunta en máximo 150 "
    "palabras, sobre la arquitectura que se entrega como contexto. Si la pregunta no tiene que ver con la nube "
    "o con el proyecto, dilo con amabilidad y vuelve al tema. " + REGLAS_COMUNES
)

PREGUNTAS_EJEMPLO = {
    "¿Y si crece 100 veces?": "¿Qué cambiaría en esta arquitectura si el número de usuarios crece 100 veces?",
    "¿Cómo bajar el costo?": "¿Qué componente de esta arquitectura cuesta más y cómo se podría bajar el costo?",
    "¿Qué falta en seguridad?": "¿Qué le falta a esta arquitectura en seguridad y cómo se agregaría?",
}
LISTAS_EJEMPLO = {
    "Ejemplo en Google Cloud": "Cloud Run\nCloud SQL\nCloud Storage\nSecret Manager\nCloud Logging",
    "Ejemplo en AWS": "AWS Lambda\nAmazon DynamoDB\nAmazon S3\nAmazon CloudWatch\nAWS Budgets\nAWS IAM",
    "Ejemplo en Azure": "Azure Virtual Machines\nAzure SQL Database\nAzure Monitor\nMi servidor de correo",
}


def _plural(n, singular, plural):
    return f"{n} {singular if n == 1 else plural}"


def _aviso_ocultos(n):
    """Frase que avisa cuántos datos personales se taparon antes de enviar el texto a Gemini."""
    if not n:
        return ""
    return "🔒 Se ocultó 1 dato personal." if n == 1 else f"🔒 Se ocultaron {n} datos personales."


def _resultado(diseno, nube):
    """Diagrama, tabla multinube, revisión de prácticas y costos de un diseño (sin IA)."""
    componentes, flechas = diseno["componentes"], [tuple(f) for f in diseno["flechas"]]
    revision = reglas.revisar_practicas([c["categoria"] for c in componentes])
    imagen = dibujo.diagrama_arquitectura(diseno["titulo"], componentes, flechas, nube)
    multinube = reglas.a_markdown(reglas.tabla_multinube(componentes))
    practicas = (f"### Buenas prácticas: {reglas.puntaje(revision)}\n"
                 "Revisión con reglas fijas, sin IA. Cada ❌ dice qué agregar.\n\n" + reglas.tabla_practicas(revision))
    cobro = ("Cómo cobra cada servicio. **No se muestran precios:** cambian con frecuencia y dependen de la "
             "región; para calcularlos se usa la calculadora oficial de cada nube.\n\n"
             + reglas.a_markdown(reglas.tabla_cobro(componentes, nube)))
    return imagen, multinube, practicas, dibujo.grafico_practicas(revision), cobro


def _nuevo_diseno(titulo, componentes, flechas, texto):
    """Memoria de la pestaña: el diseño actual y la conversación del chat (vacía)."""
    return {"titulo": titulo, "componentes": componentes, "flechas": [list(f) for f in flechas],
            "texto": texto, "historial": []}


# ---------- Diseñar ----------

def disenar(descripcion, prioridad, nube):
    """Pide a Gemini la arquitectura; si falla, usa la plantilla más parecida del catálogo."""
    if not descripcion or len(descripcion.strip()) < 20:
        return ("✍️ Describa el proyecto en al menos una frase completa.",) + (gr.skip(),) * 6
    descripcion, ocultos = reglas.ocultar_datos(descripcion.strip())
    aviso = _aviso_ocultos(ocultos) + ("\n\n" if ocultos else "")
    try:
        r = gc.preguntar(f"Proyecto: {descripcion}\nPrioridad principal: {prioridad}.",
                         esquema=Arquitectura, instrucciones=INSTRUCCIONES_DISENO)
        a = r.parsed.model_dump() if r.parsed else json.loads(r.text)
    except Exception as error:
        nombre = reglas.plantilla_parecida(descripcion)
        componentes, flechas = reglas.leer_plantilla(nombre)
        diseno = _nuevo_diseno(nombre, componentes, flechas, PLANTILLAS[nombre]["descripcion"])
        texto = (f"{aviso}⚠️ No fue posible consultar a Gemini: {error}\n\n"
                 f"Mientras tanto, se muestra la plantilla más parecida del catálogo (sin IA): **{nombre}**. "
                 f"{PLANTILLAS[nombre]['descripcion']}")
        return (texto, *_resultado(diseno, nube), diseno)

    componentes, flechas, notas = reglas.limpiar_arquitectura(a.get("componentes", []), a.get("conexiones", []))
    if len(componentes) < 2 or not flechas:
        nombre = reglas.plantilla_parecida(descripcion)
        componentes, flechas = reglas.leer_plantilla(nombre)
        notas.append(f"La propuesta de Gemini quedó incompleta; se muestra la plantilla «{nombre}».")
    decisiones = "\n".join(f"- **{d.get('decision', '')}** en lugar de {d.get('alternativa', '')}: "
                           f"{d.get('por_que', '')}" for d in a.get("decisiones", []))
    riesgos = "\n".join(f"- {x}" for x in a.get("riesgos", []))
    pasos = "\n".join(f"{i}. {p}" for i, p in enumerate(a.get("pasos", []), start=1))
    revisada = ("\n\n**Lo que la app corrigió en la propuesta:**\n" + "\n".join(f"- {n}" for n in notas)
                if notas else "\n\n_La app revisó la propuesta y no tuvo que corregir nada._")
    texto = (f"{aviso}### {a.get('titulo', 'Arquitectura propuesta')}\n{a.get('resumen', '')}\n\n"
             f"**Decisiones de diseño**\n{decisiones}\n\n**Riesgos**\n{riesgos}\n\n"
             f"**Para empezar**\n{pasos}{revisada}")
    diseno = _nuevo_diseno(a.get("titulo", "Arquitectura propuesta"), componentes, flechas, a.get("resumen", ""))
    return (texto, *_resultado(diseno, nube), diseno)


def cambiar_nube(diseno, nube):
    """Redibuja el mismo diseño con los servicios de otra nube (no usa IA)."""
    if not diseno:
        return (gr.skip(),) * 5
    return _resultado(diseno, nube)


# ---------- Plantillas ----------

def ver_plantilla(nombre, nube):
    componentes, flechas = reglas.leer_plantilla(nombre)
    diseno = _nuevo_diseno(nombre, componentes, flechas, PLANTILLAS[nombre]["descripcion"])
    return (f"**{nombre}.** {PLANTILLAS[nombre]['descripcion']}", *_resultado(diseno, nube))


# ---------- Revisar ----------

def revisar(texto):
    """Revisa una lista de servicios de cualquier nube con las 8 buenas prácticas (no usa IA)."""
    tabla, no_reconocidos, categorias = reglas.revisar_lista(texto)
    if tabla.empty and not no_reconocidos:
        return "✍️ Escriba los servicios de su arquitectura, uno por línea.", gr.skip()
    revision = reglas.revisar_practicas(categorias)
    partes = [f"### Buenas prácticas: {reglas.puntaje(revision)}",
              f"Se reconocieron {_plural(len(tabla), 'servicio', 'servicios')}."]
    if not tabla.empty:
        partes.append(reglas.a_markdown(tabla))
    if no_reconocidos:
        partes.append("**No reconocidos** (revisar la escritura; la app reconoce los nombres oficiales de las "
                      "tres nubes y algunos nombres antiguos): "
                      + ", ".join(f"«{x}»" for x in no_reconocidos))
    partes.append(reglas.tabla_practicas(revision))
    return "\n\n".join(partes), dibujo.grafico_practicas(revision)


# ---------- Preguntar ----------

def conversar(mensaje, estado):
    """Responde una pregunta sobre el diseño actual, con la conversación anterior como contexto."""
    estado = estado or _nuevo_diseno("ningún diseño todavía", [], [], "")
    historial = estado["historial"]
    usadas = sum(1 for m in historial if m["role"] == "user")
    if not mensaje or not mensaje.strip():
        return historial, "", estado, f"Preguntas usadas: {usadas} de {LIMITE_CHAT}."
    if usadas >= LIMITE_CHAT:
        return (historial, mensaje, estado,
                f"⛔ Se usaron las {LIMITE_CHAT} preguntas de este diseño. Diseñe otra arquitectura para seguir.")

    mensaje, ocultos = reglas.ocultar_datos(mensaje)
    contexto = ("Arquitectura actual: " + json.dumps(
        {"titulo": estado["titulo"], "resumen": estado["texto"], "componentes": estado["componentes"],
         "flechas": estado["flechas"]}, ensure_ascii=False))
    # La conversación se envía completa: Gemini no recuerda nada entre una consulta y otra
    conversacion = [types.Content(role="model" if m["role"] == "assistant" else "user",
                                  parts=[types.Part(text=m["content"])]) for m in historial]
    conversacion.append(types.Content(role="user", parts=[types.Part(text=mensaje)]))
    aviso = (" " + _aviso_ocultos(ocultos)) if ocultos else ""
    try:
        r = gc.preguntar(conversacion, instrucciones=INSTRUCCIONES_CHAT + "\n" + contexto)
        respuesta = r.text or "No obtuve respuesta. Intente reformular la pregunta."
    except Exception as e:
        vista = historial + [{"role": "user", "content": mensaje},
                             {"role": "assistant", "content": f"❌ No fue posible responder: {e}"}]
        return vista, mensaje, estado, f"Preguntas usadas: {usadas} de {LIMITE_CHAT}.{aviso}"

    historial = historial + [{"role": "user", "content": mensaje}, {"role": "assistant", "content": respuesta}]
    estado = {**estado, "historial": historial}
    return historial, "", estado, f"Preguntas usadas: {usadas + 1} de {LIMITE_CHAT}.{aviso}"


def contexto_actual(estado):
    """Texto que dice sobre qué arquitectura se está conversando."""
    if not estado or not estado["componentes"]:
        return (f"Todavía no hay una arquitectura. Diseñe una en la pestaña 🏗️ Diseñar para conversar sobre ella. "
                f"Máximo {LIMITE_CHAT} preguntas por diseño.")
    return f"Conversando sobre **{estado['titulo']}**. Máximo {LIMITE_CHAT} preguntas por diseño."


def _al_cambiar_estado(estado):
    """Actualiza el contexto, la conversación y el contador cuando hay un diseño nuevo."""
    if not estado:
        return contexto_actual(None), [], ""
    usadas = sum(1 for m in estado["historial"] if m["role"] == "user")
    return contexto_actual(estado), estado["historial"], f"Preguntas usadas: {usadas} de {LIMITE_CHAT}."


# ---------- Pestañas ----------

def botones_ejemplo(titulo, ejemplos, caja):
    """Un botón por ejemplo; al hacer clic, el navegador llena la caja sin pasar por el servidor."""
    gr.Markdown(f"**{titulo}** (clic para llenar la caja)")
    for etiqueta, texto in ejemplos.items():
        gr.Button(etiqueta, size="sm").click(None, None, caja, js=f"() => {json.dumps(texto)}")


def _salidas_resultado():
    """Diagrama y subpestañas con la tabla multinube, la revisión y los costos."""
    imagen = gr.Image(label="Diagrama de la arquitectura", show_label=False)   # sin etiqueta encima del título
    with gr.Tabs():
        with gr.Tab("Equivalentes"):
            multinube = gr.Markdown()
        with gr.Tab("Buenas prácticas"):
            practicas = gr.Markdown()
            grafico = gr.Image(label="Resumen por pilar", height=260)
        with gr.Tab("Cómo cobra"):
            cobro = gr.Markdown()
    return [imagen, multinube, practicas, grafico, cobro]


def pestana_disenar(estado):
    gr.Markdown("Describa un proyecto: Gemini propone la arquitectura (1 consulta) y la app la **revisa, la dibuja "
                "y la traduce a las tres nubes sin usar IA**.")
    with gr.Row():
        with gr.Column(scale=1):
            descripcion = gr.Textbox(label="Descripción del proyecto", lines=6,
                                     placeholder="Qué hace, qué datos usa, cuántos usuarios y qué tan rápido debe responder")
            prioridad = gr.Radio(["Bajo costo", "Alta disponibilidad", "Rapidez para construirla"],
                                 value="Bajo costo", label="Prioridad principal")
            boton = gr.Button("Diseñar arquitectura", variant="primary")
            botones_ejemplo("Proyectos de ejemplo", CASOS, descripcion)
            texto = gr.Markdown()
        with gr.Column(scale=2):
            nube = gr.Radio(NUBES, value="Google Cloud", label="Ver el diagrama con los servicios de")
            salidas = _salidas_resultado()
    boton.click(disenar, inputs=[descripcion, prioridad, nube], outputs=[texto, *salidas, estado])
    nube.change(cambiar_nube, inputs=[estado, nube], outputs=salidas)


def pestana_plantillas():
    gr.Markdown("Seis arquitecturas de referencia para proyectos de datos e IA. **No usan IA ni gastan cuota.**")
    with gr.Row():
        nombre = gr.Dropdown(list(PLANTILLAS), value=list(PLANTILLAS)[0], label="Plantilla", scale=2)
        nube = gr.Radio(NUBES, value="Google Cloud", label="Nube", scale=2)
    descripcion = gr.Markdown()
    salidas = _salidas_resultado()
    gr.on([nombre.change, nube.change], ver_plantilla, inputs=[nombre, nube], outputs=[descripcion, *salidas])
    return nombre, nube, descripcion, salidas


def pestana_revisar():
    gr.Markdown("Escriba los servicios de una arquitectura, **uno por línea y de cualquier nube**. La app reconoce "
                "cada servicio y revisa las 8 buenas prácticas. **No usa IA ni gasta cuota.**")
    with gr.Row():
        with gr.Column(scale=1):
            lista = gr.Textbox(label="Servicios de su arquitectura", lines=8,
                               placeholder="Cloud Run\nCloud SQL\nSecret Manager")
            boton = gr.Button("Revisar arquitectura", variant="primary")
            botones_ejemplo("Listas de ejemplo", LISTAS_EJEMPLO, lista)
        with gr.Column(scale=2):
            resultado = gr.Markdown()
            grafico = gr.Image(label="Resumen por pilar", height=260)
    boton.click(revisar, inputs=[lista], outputs=[resultado, grafico])


def pestana_preguntar(estado):
    contexto = gr.Markdown(contexto_actual(None))
    chat = gr.Chatbot(label="Conversación con el arquitecto", height=420)
    with gr.Row():
        mensaje = gr.Textbox(show_label=False, scale=4, placeholder="Escriba su pregunta y presione Enter")
        enviar = gr.Button("Enviar", scale=1)
    contador = gr.Markdown()
    botones_ejemplo("Preguntas de ejemplo", PREGUNTAS_EJEMPLO, mensaje)
    # Cada diseño nuevo empieza una conversación nueva (y cada respuesta actualiza la vista)
    estado.change(_al_cambiar_estado, inputs=[estado], outputs=[contexto, chat, contador])
    enviar.click(conversar, inputs=[mensaje, estado], outputs=[chat, mensaje, estado, contador])
    mensaje.submit(conversar, inputs=[mensaje, estado], outputs=[chat, mensaje, estado, contador])
