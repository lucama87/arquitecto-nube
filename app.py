"""
Arquitecto en la nube: app web para diseñar y revisar arquitecturas de proyectos de datos e IA,
con sus equivalentes en Google Cloud, AWS y Azure.

Pestañas: Inicio, Diseñar, Plantillas, Revisar y Preguntar.
Los servicios están en arquitecto.py; el catálogo, en catalogo.py; las reglas fijas, en reglas.py;
los dibujos, en dibujo.py.
"""
import os
import gradio as gr

import arquitecto
import gemini_cliente as gc

INICIO = """## ¿Qué hace esta app?
| Pestaña | Para qué sirve | ¿Usa Gemini? |
|---|---|---|
| 🏗️ **Diseñar** | Se describe un proyecto y se obtiene su arquitectura: diagrama, decisiones, riesgos, equivalentes en las tres nubes, revisión de buenas prácticas y cómo cobra cada servicio. | Sí, 1 consulta por diseño |
| 🧩 **Plantillas** | Seis arquitecturas de referencia para proyectos de datos e IA, en la nube que se elija. | No |
| ✅ **Revisar** | Se escriben los servicios de una arquitectura (de cualquier nube) y la app revisa 8 buenas prácticas. | No |
| 💬 **Preguntar** | Conversa con el arquitecto sobre el diseño: hasta 10 preguntas por diseño. | Sí |

**Regla de la app:** Gemini propone; el catálogo y las reglas fijas comprueban, dibujan y traducen a cada nube."""


def estado_cuota():
    return f"**Cuota de hoy:** quedan {gc.consultas_restantes()} de {gc.LIMITE_DIARIO} consultas."


def probar_conexion():
    """Hace una consulta corta a Gemini para verificar la clave y el modelo."""
    try:
        r = gc.preguntar("Responde en una sola frase: ¿qué hace un arquitecto de soluciones en la nube?")
        return "✅ Conexión correcta. Gemini respondió:\n" + r.text, estado_cuota()
    except Exception as e:
        return f"❌ No fue posible conectar con Gemini: {e}", estado_cuota()


with gr.Blocks(title="Arquitecto en la nube") as demo:
    gr.Markdown("# 🏗️ Arquitecto en la nube\n"
                "Computación en la Nube · Facultad de Estadística, Universidad Santo Tomás")
    diseno_actual = gr.State(None)     # arquitectura diseñada más reciente de esta persona (la usa el chat)

    with gr.Tabs():
        with gr.Tab("Inicio"):
            gr.Markdown(INICIO)
            cuota = gr.Markdown(estado_cuota())
            boton_prueba = gr.Button("Probar conexión con Gemini", variant="primary")
            salida_prueba = gr.Textbox(label="Resultado de la prueba", lines=3)
            boton_prueba.click(probar_conexion, outputs=[salida_prueba, cuota])
        with gr.Tab("🏗️ Diseñar"):
            arquitecto.pestana_disenar(diseno_actual)
        with gr.Tab("🧩 Plantillas"):
            plantilla, nube, descripcion, salidas = arquitecto.pestana_plantillas()
        with gr.Tab("✅ Revisar"):
            arquitecto.pestana_revisar()
        with gr.Tab("💬 Preguntar"):
            arquitecto.pestana_preguntar(diseno_actual)

    gr.Markdown("⚠️ No escriba claves, contraseñas ni datos personales: en la capa gratuita de Gemini, "
                "Google puede usar las consultas para mejorar sus productos.")
    demo.load(estado_cuota, outputs=cuota)      # actualiza la cuota al abrir la página
    demo.load(arquitecto.ver_plantilla, inputs=[plantilla, nube], outputs=[descripcion, *salidas])


if __name__ == "__main__":
    # Render asigna el puerto en la variable PORT; en el computador se usa 7860.
    demo.launch(server_name="0.0.0.0", server_port=int(os.environ.get("PORT", "7860")))
