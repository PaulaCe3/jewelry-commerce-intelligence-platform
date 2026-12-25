"""Generate a native editable report from the documented v1 results."""
import argparse
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    folder = args.run.resolve()
    if (root / "data/aurelia/ds").resolve() not in folder.parents:
        parser.error("select a private Aurelia DS run")
    if folder.name != "v1":
        parser.error("the report narrative refers to the validated v1 run")
    doc = Document()
    for style in ("Normal", "Title", "Heading 1"):
        font = doc.styles[style].font
        font.name = "Switzer" if style == "Normal" else "Space Grotesk"
        font.color.rgb = RGBColor.from_string("253035" if style == "Normal" else "3E5862")
    doc.styles["Normal"].font.size = Pt(11)
    doc.add_paragraph("PLATHEL")
    section = ""
    figures = {"Demanda": "demand", "Clientes": "customers", "Cancelación": "risk"}
    table = None
    for line in (root / "docs/AURELIA_DS.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            if not set(line) - set("|:- "):
                continue
            values = [cell.strip() for cell in line.strip("|").split("|")]
            if table is None:
                table = doc.add_table(rows=0, cols=len(values))
                table.style = "Light Shading Accent 1"
            for cell, value in zip(table.add_row().cells, values, strict=True):
                cell.text = value
            continue
        table = None
        if line.startswith("## "):
            if section in figures:
                doc.add_picture(str(folder / (figures[section] + ".png")), width=Inches(6.1))
            section = line[3:]
            doc.add_heading(section, level=1)
        elif line.startswith("# "):
            doc.add_heading(line[2:].replace(" | ", " — "), level=0)
        elif line and not line.startswith("```"):
            doc.add_paragraph(line.replace("`", ""))
    with (folder / "Aurelia_Data_Science.docx").open("xb") as output:
        doc.save(output)


if __name__ == "__main__":
    main()
