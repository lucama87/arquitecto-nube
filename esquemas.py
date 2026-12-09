"""
Formulario (esquema JSON) que Gemini debe llenar en el Arquitecto en la nube.

Con un esquema, Gemini no responde texto libre sino un JSON con estos campos exactos.
Así la app puede revisar la arquitectura con reglas fijas y dibujarla ella misma.
"""
from pydantic import BaseModel, Field


class Componente(BaseModel):
    nombre: str = Field(description="Nombre corto del componente en el proyecto, de 1 a 4 palabras")
    categoria: str = Field(description="Una categoría exacta de la lista que se entrega en las instrucciones")
    funcion: str = Field(description="Qué hace este componente en el proyecto, en una frase corta")


class Conexion(BaseModel):
    origen: str = Field(description="Nombre exacto de un componente de la lista")
    destino: str = Field(description="Nombre exacto de otro componente de la lista")
    accion: str = Field(description="Verbo o frase corta que describe el paso, de 1 a 4 palabras")


class Decision(BaseModel):
    decision: str = Field(description="Qué se eligió, por ejemplo: Cloud Run para la API")
    alternativa: str = Field(description="Qué otra opción había, por ejemplo: GKE")
    por_que: str = Field(description="Por qué se prefirió, en una o dos frases")


class Arquitectura(BaseModel):
    titulo: str = Field(description="Nombre corto de la solución, máximo 8 palabras")
    resumen: str = Field(description="Qué hace la solución y cómo fluyen los datos, en tres o cuatro frases")
    componentes: list[Componente] = Field(description="De 4 a 9 componentes, incluidos los externos")
    conexiones: list[Conexion] = Field(description="De 3 a 10 flechas entre los componentes")
    decisiones: list[Decision] = Field(description="De 2 a 4 decisiones de diseño con su alternativa")
    riesgos: list[str] = Field(description="De 2 a 3 riesgos o puntos débiles de la solución")
    pasos: list[str] = Field(description="De 3 a 5 pasos para empezar a construirla")
