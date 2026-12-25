"""Build three private Word editions from the executed v2 demonstration."""
import argparse
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
EXECUTIVE = """# Aurelia Jewelry | Informe ejecutivo
La demostración de PLATHEL evaluó cuánto podría aportar la ciencia de datos a la planificación, la comprensión de clientes y la revisión de pedidos. Se trabajó con una tienda ficticia y escenarios de capacidad.
## Planificar las próximas cuatro semanas
El pronóstico redujo el error de demanda entre 25 % y 31 % en los dos escenarios base reservados. Resulta un candidato para una futura validación con ventas y disponibilidad observadas. No se estimaron cantidades óptimas de inventario.
## Entender la actividad de los compradores
Los patrones de recencia, gasto y uso de promociones ayudaron a describir cada ventana. Los perfiles cambiaron demasiado entre años para usarlos como etiquetas persistentes. Antes de probar comunicaciones diferenciadas conviene contrastar su estabilidad con observaciones reales.
## Revisar pedidos con riesgo de cancelación
El modelo ordenó pedidos por riesgo mejor que una probabilidad constante. Con el costo ilustrativo elegido no produjo alertas ni ahorro. No se justifica automatizar revisiones. Una validación prospectiva debería estimar el costo de revisar y medir qué cambia cuando se interviene.
"""
DIDACTIC = """# Aurelia Jewelry | Manual para Paula
## 1. Preparar y explorar
Ejecutá run.py con un destino privado nuevo. Primero se usa 42 y 73 para desarrollo. Revisá los cuantiles, la dispersión y el porcentaje de ceros. Un cero puede ser ausencia de demanda o ausencia de pedidos por una restricción de capacidad. La simulación conserva ambos resultados.
## 2. Comparar pronósticos
En cada origen se usan solo semanas anteriores. Restá las unidades reales al pronóstico de cada una de las cuatro semanas y promediá el valor absoluto para obtener MAE. El modelo armónico combina una pendiente y un ciclo anual. Compará sus errores con el baseline fijado en desarrollo. Leé cobertura como proporción de valores incluidos en el intervalo y ancho como costo en precisión.
## 3. Interpretar los perfiles
Recencia mide días desde el último pedido elegible, frecuencia cuenta pedidos, gasto suma importes y afinidad promocional divide pedidos con promoción por el total. Logaritmo y escalado moderan diferencias de magnitud. Usá silhouette para ver separación y ARI para comprobar cuánto se repite la agrupación. Compará únicamente compradores comunes entre ventanas. Un buen resultado de remuestreo puede coexistir con un ARI temporal bajo.
## 4. Interpretar el riesgo
El resultado vale uno si la cancelación ocurre dentro de siete días. Separá el entrenamiento, la validación y la prueba por fecha. La precisión indica qué proporción de alertas corresponde a cancelaciones y el recall qué proporción de cancelaciones recibió alerta. Calculá el costo como FP más cuatro veces FN. Si no hay alertas, el costo depende solo de cancelaciones omitidas. No vuelvas a ajustar el umbral mirando la prueba.
## 5. Revisar la evidencia
Abrí frozen.json, evaluation.json y review.ipynb. Verificá que el modelo y umbral correspondan a lo fijado en desarrollo. Contrastá semillas y capacidad. El resultado sirve para aprender a evaluar decisiones y requiere nueva evidencia para uso comercial.
"""


def build(folder, name, text, figures):
    doc = Document()
    for style in ("Normal", "Title", "Heading 1"):
        font = doc.styles[style].font
        font.name = "Switzer" if style == "Normal" else "Space Grotesk"
        font.color.rgb = RGBColor.from_string("253035" if style == "Normal" else "3E5862")
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_paragraph("PLATHEL")
    section = ""
    for line in text.splitlines():
        if line.startswith("## "):
            if section in figures:
                doc.add_picture(str(folder / figures[section]), width=Inches(6.1))
            section = line[3:]
            doc.add_heading(section, 1)
        elif line.startswith("# "):
            doc.add_heading(line[2:].replace(" | ", " — "), 0)
        elif line and not line.startswith("```"):
            doc.add_paragraph(line.replace("`", "").replace("[protocolo aprobado](AURELIA_DS_V2_PROTOCOL.md)", "protocolo aprobado"))
    with (folder / f"{name}.docx").open("xb") as stream:
        doc.save(stream)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    folder = args.run.resolve()
    if folder != (ROOT / "data/aurelia/ds/v2").resolve():
        parser.error("the narrative describes the validated private v2 run")
    build(folder, "Informe_tecnico", (ROOT / "docs/AURELIA_DS_V2.md").read_text(encoding="utf-8"),
          {"Demanda": "demand.png", "Clientes": "profiles.png", "Cancelación": "risk.png"})
    build(folder, "Informe_ejecutivo", EXECUTIVE, {})
    build(folder, "Manual_Paula", DIDACTIC, {})


if __name__ == "__main__":
    main()
