"""Render the Aurelia report with installed, unbundled brand fonts."""
import argparse
from base64 import b64encode
from html import escape
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("docx", type=Path)
    parser.add_argument("--fonts", required=True, type=Path)
    parser.add_argument("--browser", required=True, type=Path)
    args = parser.parse_args()
    source = args.docx.resolve()
    root = Path(__file__).resolve().parents[2]
    if (root / "data/aurelia/ds").resolve() not in source.parents:
        parser.error("use a private Aurelia DS report")
    output = source.with_suffix(".pdf")
    if output.exists():
        parser.error("PDF already exists")
    doc = Document(source)
    def encoded(path):
        return b64encode(path.read_bytes()).decode("ascii")
    parts = []
    for node in doc.element.body:
        if node.tag.endswith("}tbl"):
            table = Table(node, doc)
            rows = []
            for i, row in enumerate(table.rows):
                tag = "th" if i == 0 else "td"
                rows.append("<tr>" + "".join(f"<{tag}>{escape(c.text)}</{tag}>" for c in row.cells) + "</tr>")
            parts.append("<table>" + "".join(rows) + "</table>")
        if node.tag.endswith("}p"):
            paragraph = Paragraph(node, doc)
            tag = {"Title": "h1", "Heading 1": "h2"}.get(paragraph.style.name, "p")
            if paragraph.text:
                parts.append(f"<{tag}>{escape(paragraph.text)}</{tag}>")
            for blip in paragraph._p.xpath(".//a:blip"):
                rel = blip.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"]
                picture = b64encode(doc.part.related_parts[rel].blob).decode("ascii")
                parts.append(f'<figure><img src="data:image/png;base64,{picture}" width="580"></figure>')
    css = """
    @page { size: letter; margin: 0.7in 0.85in; }
    @font-face {font-family: Switzer; src: url(data:font/otf;base64,SWITZER);}
    @font-face {font-family: Space; src: url(data:font/ttf;base64,SPACE); font-weight: bold;}
    body {font-family: Switzer; font-size: 11pt; color: #253035; line-height: 1.25;}
    h1, h2 {font-family: Space; color: #3E5862;}
    th, td {padding: 4pt; border-bottom: 1px solid #3E5862;}
    th {color: #3E5862;}
    figure {margin: 12px 0; break-inside: avoid;}
    h2 {break-after: avoid;}
    """
    css = css.replace("SWITZER", encoded(args.fonts / "Switzer-Regular.otf"))
    css = css.replace("SPACE", encoded(args.fonts / "SpaceGrotesk-Bold.ttf"))
    with TemporaryDirectory() as tmp:
        html = Path(tmp) / "report.html"
        html.write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Aurelia Data Science</title>'
                        f"<style>{css}</style><body>{''.join(parts)}</body></html>", encoding="utf-8")
        subprocess.run([str(args.browser), "--headless", "--disable-gpu", "--no-first-run",
                        "--no-pdf-header-footer", f"--user-data-dir={Path(tmp) / 'profile'}",
                        f"--print-to-pdf={output}", html.as_uri()], check=True, timeout=60)
    if not output.is_file():
        raise RuntimeError("Browser did not create the PDF")


if __name__ == "__main__":
    main()
