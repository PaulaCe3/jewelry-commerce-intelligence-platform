"""Native editable Word edition of the accepted private BI report.

Reuses the reviewed editorial content and real captures, never the data pipeline.
Requires python-docx/lxml and existing private resources; no downloads or installs.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.opc.part import Part
from lxml import html
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing, Group, Rect
from reportlab.graphics.svgpath import SvgPath
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[2]
NS_SVG = 'http://schemas.microsoft.com/office/drawing/2016/SVG/main'
WIDTH = 263


def font(run, name='Switzer', size=10.5, color='404245'):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    rf = run._element.get_or_add_rPr().get_or_add_rFonts()
    for key in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
        rf.set(qn('w:'+key), name)
    for key in ('asciiTheme', 'hAnsiTheme', 'cstheme', 'eastAsiaTheme'):
        rf.attrib.pop(qn('w:'+key), None)


def paragraph(parent, text='', size=10.5, face='Switzer', color='404245', before=0, after=7, style=None):
    p = parent.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.12
    font(p.add_run(text), face, size, color)
    return p


def shade(cell, color):
    x = OxmlElement('w:shd'); x.set(qn('w:fill'), color)
    cell._tc.get_or_add_tcPr().append(x)


def configure_table(t, widths, borders=False):
    t.autofit = False
    for col, width in zip(t.columns, widths):
        col.width = Mm(width)
    for row in t.rows:
        pr = row._tr.get_or_add_trPr()
        pr.append(OxmlElement('w:cantSplit'))
        for cell, width in zip(row.cells, widths):
            cell.width = Mm(width); cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            cp = cell._tc.get_or_add_tcPr()
            margins = OxmlElement('w:tcMar')
            for edge, val in [('top',70),('left',95),('bottom',70),('right',95)]:
                e = OxmlElement('w:'+edge); e.set(qn('w:w'),str(val)); e.set(qn('w:type'),'dxa'); margins.append(e)
            cp.append(margins)
    p = t._tbl.tblPr
    b = OxmlElement('w:tblBorders')
    for edge in ['top','left','bottom','right','insideH','insideV']:
        e = OxmlElement('w:'+edge); e.set(qn('w:val'),'single' if borders and edge=='insideH' else 'nil')
        e.set(qn('w:sz'),'3'); e.set(qn('w:color'),'D1D3D3'); b.append(e)
    p.append(b)


def blank(cell):
    p = cell.paragraphs[0]
    p.paragraph_format.space_after=Pt(0)
    p.paragraph_format.space_before=Pt(0)
    p.paragraph_format.line_spacing=Pt(1)
    font(p.add_run(''),size=1)


def picture(parent, path, width, svg=None):
    p = parent.add_paragraph(); p.paragraph_format.space_after=Pt(3)
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    inline=p.add_run().add_picture(str(path),width=Mm(width))
    if svg:
        # Original official SVG is embedded without changing paths or proportions.
        package=p.part.package
        part=Part(package.next_partname('/word/media/image%d.svg'),'image/svg+xml',svg.read_bytes(),package)
        rid=p.part.relate_to(part,RT.IMAGE)
        blip=inline._inline.xpath('.//a:blip')[0]
        extlist=OxmlElement('a:extLst'); ext=OxmlElement('a:ext')
        ext.set('uri','{96DAC541-7B7A-43D3-8B79-37D633B846F1}')
        from lxml import etree
        svg_blip=etree.Element('{'+NS_SVG+'}svgBlip',nsmap={'asvg':NS_SVG})
        svg_blip.set(qn('r:embed'),rid); ext.append(svg_blip);extlist.append(ext);blip.append(extlist)
    return p


def raster_logo(svg, target, poppler):
    root=ET.parse(svg).getroot(); drawing=Drawing(5266,700);g=Group()
    if svg.stem=='image3':drawing.add(Rect(0,0,5266,700,fillColor=HexColor('#141616'),strokeColor=None))
    for el in root[0]:
        p=SvgPath(el.attrib['d'],fillColor=HexColor(root[0].attrib['fill']),strokeColor=None)
        sub=Group(p);shift=re.search(r'translate\(([-\d.]+)\s+([-\d.]+)\)',el.attrib.get('transform',''))
        if shift:sub.translate(float(shift[1]),float(shift[2]))
        g.add(sub)
    drawing.add(g);temp=target.with_suffix('.pdf');renderPDF.drawToFile(drawing,str(temp))
    subprocess.run([str(poppler),'-singlefile','-png','-scale-to','1800',str(temp),str(target.with_suffix(''))],check=True,capture_output=True)


def build(source, output, poppler, space_alias=None):
    source=source.resolve();output=output.resolve()
    if any(ROOT/'ENTREGABLES' not in p.parents for p in [source,output]):
        raise ValueError('Only private editions under ENTREGABLES')
    dest=output/'PLATHEL_Aurelia_Data_Analytics_BI_v1_Word.docx'
    if dest.exists():raise FileExistsError('Never overwrite an existing Word edition')
    evidence=json.loads((source/'evidencias/validation_results.json').read_text(encoding='utf-8'))
    if len(evidence['cases'])!=28 or not all(x['dax_pass'] for x in evidence['cases']):
        raise ValueError('Executed evidence is missing or incompatible')
    root=html.fromstring((source/'fuente/entregable.html').read_text(encoding='utf-8'))
    pages=root.xpath('//section[contains(@class,"page")]')
    if len(pages)!=12:raise ValueError('Expected the reviewed twelve-page source')
    assets=output/'fuente/recursos';assets.mkdir(parents=True,exist_ok=True)
    (output/'qa').mkdir(parents=True,exist_ok=True)
    for name in ['image3','image5']:
        svg=assets/(name+'.svg')
        if not svg.exists():svg.write_bytes((source/'fuente/recursos'/svg.name).read_bytes())
        raster_logo(svg,assets/(name+'.png'),poppler)
    # Diagram stays a labeled illustration; editable SVG is retained alongside DOCX.
    svg=root.xpath('//svg')[0]
    from lxml import etree
    (assets/'modelo.svg').write_bytes(etree.tostring(svg))
    subprocess.run([str(poppler),'-f','4','-l','4','-singlefile','-png','-scale-to','2800',str(source/'PLATHEL_Aurelia_Data_Analytics_BI_v1.pdf'),str(output/'qa/model-source')],check=True,capture_output=True)
    from PIL import Image
    im=Image.open(output/'qa/model-source.png');im.crop((300,510,2450,1090)).save(assets/'modelo.png')

    doc=Document();sec=doc.sections[0]
    sec.page_width=Mm(297);sec.page_height=Mm(210)
    sec.top_margin=Mm(22);sec.bottom_margin=Mm(12);sec.left_margin=sec.right_margin=Mm(17)
    sec.header_distance=Mm(9);sec.footer_distance=Mm(7);sec.different_first_page_header_footer=True
    for name in ['Normal','Title','Heading 1','Heading 2','Caption','Header','Footer']:
        style=doc.styles[name];style.font.name='Space Grotesk' if name in ['Title','Heading 1','Heading 2'] else 'Switzer'
        style.font.bold=False
        style.font.size=Pt(10.5);style.paragraph_format.space_after=Pt(7)
        rf=style.element.get_or_add_rPr().get_or_add_rFonts()
        for key in ('ascii','hAnsi','cs','eastAsia'):rf.set(qn('w:'+key),style.font.name)
        for key in ('asciiTheme','hAnsiTheme','cstheme','eastAsiaTheme'):rf.attrib.pop(qn('w:'+key),None)
    doc.styles['Heading 1'].paragraph_format.keep_with_next=True
    doc.styles['Heading 2'].paragraph_format.keep_with_next=True
    doc.styles['Footer'].font.size=Pt(7)
    for part in [sec.header,sec.footer,sec.first_page_footer]:
        part.paragraphs[0].paragraph_format.space_after=Pt(0)
        part.paragraphs[0].paragraph_format.line_spacing=Pt(1)
        font(part.paragraphs[0].add_run(''),size=1)
    header=sec.header.add_table(rows=1,cols=2,width=Mm(WIDTH));configure_table(header,[80,WIDTH-80])
    for cell in header.rows[0].cells:blank(cell)
    hp=picture(header.cell(0,0),assets/'image5.png',32,assets/'image5.svg');hp.alignment=WD_ALIGN_PARAGRAPH.LEFT
    hp=paragraph(header.cell(0,1),'AURELIA JEWELRY / DATA ANALYTICS & BI v1',7,color='5F5D5C',after=0)
    hp.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    for footer in [sec.footer,sec.first_page_footer]:
        ft=footer.add_table(rows=1,cols=3,width=Mm(WIDTH));configure_table(ft,[105,53,105])
        for cell in ft.rows[0].cells:
            blank(cell);cell.paragraphs[0].paragraph_format.line_spacing=1.0
        font(ft.cell(0,0).paragraphs[0].add_run('PLATHEL / CASO SINTÉTICO'),size=7,color='5F5D5C')
        p=ft.cell(0,1).paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER;font(p.add_run('05 DIC 2026'),size=7,color='5F5D5C')
        p=ft.cell(0,2).paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
        field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
        font(p.add_run(' / '),size=7,color='5F5D5C')
        total=OxmlElement('w:fldSimple');total.set(qn('w:instr'),'NUMPAGES');p._p.append(total)

    def txt(el):
        for br in el.xpath('.//br'):
            br.tail='\n'+(br.tail or '')
        return el.text_content().strip().replace('PDF corporativo; fuente HTML editable;', 'PDF corporativo; documento Word editable;')

    def content(el,parent,width=WIDTH):
        tag=el.tag.rsplit('}',1)[-1];cls=el.get('class','').split()
        if tag in ['footer'] or 'top' in cls:return
        if tag=='h2':paragraph(parent,txt(el),26,'Space Grotesk','141616',after=12,style='Heading 1')
        elif tag=='h3':paragraph(parent,txt(el),14,'Space Grotesk','141616',before=7,after=5,style='Heading 2')
        elif tag=='p':paragraph(parent,txt(el),11.5 if 'lead' in cls else 10.5,after=9)
        elif tag=='svg':picture(parent,assets/'modelo.png',min(width,220))
        elif tag=='img' and 'capture' in cls:
            picture(parent,assets/Path(el.get('src')).name,min(width,225))
        elif tag=='table':
            rows=el.xpath('./thead/tr|./tbody/tr');n=len(rows[0]);t=parent.add_table(rows=len(rows),cols=n)
            if n==3:widths=[width*.35,width*.22,width*.43] if width<150 else [width*.29,width*.35,width*.36]
            else:widths=[width/n]*n
            configure_table(t,widths,True)
            for i,(row,node) in enumerate(zip(t.rows,rows)):
                for cell,col in zip(row.cells,node):
                    blank(cell);p=cell.paragraphs[0];p.paragraph_format.line_spacing=1.08;p.paragraph_format.space_after=Pt(0)
                    font(p.add_run(txt(col)), 'Switzer Semibold' if i==0 else 'Switzer',8.5 if width<150 else 9,'EEEFEF' if i==0 else '141616')
                    if i==0:shade(cell,'404245')
                    elif i%2==0:shade(cell,'EEEFEF')
                if i==0:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        elif tag=='div' and any(x in cls for x in ['columns','three','flow']):
            nodes=list(el);t=parent.add_table(rows=1,cols=len(nodes));configure_table(t,[width/len(nodes)]*len(nodes))
            for cell,node in zip(t.rows[0].cells,nodes):
                blank(cell)
                if node.tag=='table':content(node,cell,width/len(nodes)-5)
                else:
                    for child in node:content(child,cell,width/len(nodes)-5)
        elif tag=='div' and 'eyebrow' in cls:paragraph(parent,txt(el),8,'Switzer Semibold','3E5862',after=5)
        elif tag=='div' and 'number' in cls:paragraph(parent,txt(el),34,'Space Grotesk','3E5862',after=3)
        elif tag=='div' and 'metric' in cls:paragraph(parent,txt(el),8,after=8)
        elif tag=='div' and ('source' in cls or 'shot-note' in cls):paragraph(parent,txt(el),7.5,color='5F5D5C',before=7,after=4)
        elif tag=='b':paragraph(parent,txt(el),20,'Space Grotesk','657B56',after=6)
        else:
            for child in el:content(child,parent,width)

    cover=doc.add_table(rows=1,cols=1);configure_table(cover,[WIDTH]);cell=cover.cell(0,0);shade(cell,'141616');blank(cell)
    cover.alignment=WD_TABLE_ALIGNMENT.CENTER
    mar=cell._tc.get_or_add_tcPr().find(qn('w:tcMar'))
    for edge,val in [('top',680),('left',790),('bottom',560),('right',790)]:mar.find(qn('w:'+edge)).set(qn('w:w'),str(val))
    picture(cell,assets/'image3.png',56,assets/'image3.svg').alignment=WD_ALIGN_PARAGRAPH.LEFT
    paragraph(cell,'DATA · AI · AUTOMATION',8,color='B9BABA',after=34)
    paragraph(cell,'PROYECTO 01 / ENTREGA ANALÍTICA',8,'Switzer Semibold','B9BABA',after=12)
    paragraph(cell,'Data Analytics\n& Business Intelligence',40,'Space Grotesk','EEEFEF',after=16)
    paragraph(cell,'Aurelia Jewelry',17,color='D1D3D3',after=30)
    paragraph(cell,'Jewelry Commerce Intelligence Platform\nDemostración sintética original de PLATHEL.\nAceptación acotada al snapshot local validado.',10.5,color='D1D3D3',after=10)
    for page in pages[1:]:
        bp=doc.add_page_break();bp.paragraph_format.space_after=Pt(0);bp.paragraph_format.line_spacing=Pt(1)
        for run in bp.runs:font(run,size=1)
        for el in page:content(el,doc)
    if space_alias:
        # Some existing local faces expose a legacy Word family in name ID 1.
        # Alias maps the same verified face; it never edits the font or replaces it.
        from lxml import etree
        ft_part=doc.part.part_related_by(RT.FONT_TABLE)
        ft=etree.fromstring(ft_part.blob)
        f=OxmlElement('w:font');f.set(qn('w:name'),'Space Grotesk')
        alt=OxmlElement('w:altName');alt.set(qn('w:val'),space_alias);f.append(alt);ft.append(f)
        ft_part._blob=etree.tostring(ft,xml_declaration=True,encoding='UTF-8',standalone=True)
    cp=doc.core_properties;cp.title='Aurelia Jewelry — Data Analytics & Business Intelligence v1';cp.author='PLATHEL';cp.last_modified_by='PLATHEL';cp.subject='Demostración sintética; aceptación acotada, V16 pendiente';cp.keywords='PLATHEL, Aurelia, sintético, BI';cp.comments=''
    doc.save(dest)
    print(json.dumps({'docx':dest.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_pages':12},ensure_ascii=True))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--poppler',type=Path,required=True)
    p.add_argument('--space-alias',help='Optional verified legacy family of the same local Space Grotesk face, never another font')
    args=p.parse_args();build(args.source,args.output,args.poppler,args.space_alias)
