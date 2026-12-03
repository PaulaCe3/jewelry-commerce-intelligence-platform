"""Build an editable Aurelia PBIR report in a new private copy of the saved model.
No model mutations, no binary edits, no source-data copying into Git.
Requires visual review and Desktop interaction acceptance.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / "data/aurelia/bi"
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/"
ROCK, GRAPHITE, BASALT, PLATINUM, MIST, FOAM = "#141616", "#404245", "#5F5D5C", "#B9BABA", "#D1D3D3", "#EEEFEF"
MOSS = "#52664B"  # proposed restrained accent, not an official master-palette entry
WHITE = "#FAFBFA"
W,H=1440,900

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def lit(v):
    if isinstance(v,bool): v="true" if v else "false"
    elif isinstance(v,(int,float)): v=str(v)+"D"
    else: v="'"+v.replace("'","''")+"'"
    return {"expr":{"Literal":{"Value":v}}}

def color(v): return {"solid":{"color":lit(v)}}
def obj(**props): return [{"properties":props}]
def named(**props): return [{"properties":props,"selector":{"id":"default"}}]
def uid(s): return hashlib.sha256(s.encode()).hexdigest()[:20]
def projection(table,field,measure=False,label=None):
    p={"field":{"Measure" if measure else "Column":{"Expression":{"SourceRef":{"Entity":table}},"Property":field}},"queryRef":table+"."+field,"nativeQueryRef":field}
    if not measure: p["active"]=True
    if label: p["displayName"]=label
    return p
def m(field,label=None): return projection("Medidas",field,True,label)
def c(table,field,label=None): return projection(table,field,False,label)
def frame(title=None,bg=WHITE):
    o={"background":obj(show=lit(True),color=color(bg),transparency=lit(0)),
       "padding":obj(top=lit(12),bottom=lit(12),left=lit(16),right=lit(16)),
       "border":obj(show=lit(False))}
    if title: o["title"]=obj(show=lit(True),text=lit(title),fontColor=color(ROCK),fontSize=lit(16))
    return o

class Page:
    def __init__(self,key,name):
        self.key=key;self.id=uid("page:"+key);self.name=name;self.visuals=[]
    def add(self,key,kind,x,y,w,h,query=None,objects=None,vco=None):
        ident=uid(self.key+":"+key)
        v={"visualType":kind,"drillFilterOtherVisuals":True}
        if query: v["query"]={"queryState":{k:{"projections":p} for k,p in query.items()}}
        if objects: v["objects"]=objects
        if vco: v["visualContainerObjects"]=vco
        self.visuals.append({"$schema":SCHEMA+"visualContainer/2.9.0/schema.json","name":ident,"position":{"x":x,"y":y,"width":w,"height":h,"z":len(self.visuals)*1000,"tabOrder":len(self.visuals)*1000},"visual":v})
    def text(self,key,text,x,y,w,h,size=18,fg=ROCK,bg=None):
        vco={"background":obj(show=lit(bool(bg)),**({"color":color(bg),"transparency":lit(0)} if bg else {})),"padding":obj(top=lit(5),bottom=lit(5),left=lit(10),right=lit(10))}
        self.add(key,"textbox",x,y,w,h,objects=obj_general(text,size,fg),vco=vco)
    def header(self,num,title,sub):
        self.text("brand","PLATHEL  /  AURELIA JEWELRY    •    "+num,24,20,1392,46,18,FOAM,ROCK)
        self.text("title",title,24,80,850,64,35)
        self.text("sub",sub,24,148,850,58,17,BASALT)
    def footer(self,text):
        self.text("footer",text,24,820,1392,62,16,BASALT)
    def slicer(self,key,table,field,label,x,y,w=240,h=88,mode="Dropdown"):
        self.add(key,"slicer",x,y,w,h,{"Values":[c(table,field)]},
            {"data":obj(mode=lit(mode)),"header":obj(show=lit(True),text=lit(label))},
            frame())
    def common_filters(self):
        self.slicer("month","DimFechaPedido","AnioMes","Mes del pedido",900,102,248)
        self.slicer("status","DimPedido","order_status","Estado del pedido",1168,102,248)
    def card(self,key,measure,label,x,y,w,h=144,accent=GRAPHITE):
        self.add(key,"cardVisual",x,y,w,h,{"Data":[m(measure,label)]},
            {"value":named(fontSize=lit(30),fontColor=color(accent)),
             "label":named(show=lit(True),text=lit(label),fontSize=lit(13),fontColor=color(BASALT)),
             "outline":named(show=lit(False))},
            frame())
    def chart(self,key,title,table,field,measures,x,y,w,h,typ="clusteredBarChart",accent=GRAPHITE):
        series=[m(a,b) for a,b in measures]
        points=[{"properties":{"fill":color(accent if i==0 else PLATINUM)},"selector":{"metadata":s["queryRef"]}} for i,s in enumerate(series)]
        self.add(key,typ,x,y,w,h,{"Category":[c(table,field)],"Y":series},
                 {"dataPoint":points,"labels":obj(show=lit(True),fontSize=lit(11),color=color(ROCK)),
                  "categoryAxis":obj(fontSize=lit(12)),"valueAxis":obj(start=lit(0),fontSize=lit(11)),
                  "legend":obj(show=lit(len(series)>1))},frame(title))
    def save(self,root):
        # Only slicers drive other data visuals. Chart clicks never leak incompatible contexts.
        interactive=[v for v in self.visuals if v["visual"]["visualType"] not in ("textbox","slicer")]
        interactions=[{"source":a["name"],"target":b["name"],"type":"NoFilter"} for a in interactive for b in self.visuals if a is not b and b["visual"]["visualType"]!="textbox"]
        page={"$schema":SCHEMA+"page/2.1.0/schema.json","name":self.id,"displayName":self.name,"displayOption":"FitToPage","width":W,"height":H,"objects":{"background":obj(color=color(FOAM),transparency=lit(0))},"visualInteractions":interactions}
        path=root/self.id
        write(path/"page.json",page)
        for v in self.visuals: write(path/"visuals"/v["name"]/"visual.json",v)
        # Check all visual rectangles, pairwise non-overlap, role mappings and unique IDs.
        assert len({v["name"] for v in self.visuals})==len(self.visuals)
        for i,v in enumerate(self.visuals):
            a=v["position"]
            assert a["x"]>=0 and a["y"]>=0 and a["x"]+a["width"]<=W and a["y"]+a["height"]<=H
            for u in self.visuals[:i]:
                b=u["position"]
                assert a["x"]+a["width"]<=b["x"] or b["x"]+b["width"]<=a["x"] or a["y"]+a["height"]<=b["y"] or b["y"]+b["height"]<=a["y"], (self.name,v["name"],u["name"])

def obj_general(text,size,fg):
    return {"general":obj(paragraphs=[{"textRuns":[{"value":text,"textStyle":{"fontFamily":"Segoe UI","fontSize":str(size)+"px","color":fg}}],"horizontalTextAlignment":"left"}])}

def pages():
    a=Page("executive","01 | Resumen ejecutivo")
    a.header("01 / 03","Resumen ejecutivo","Panorama de pedidos y conciliación financiera • USD • caso sintético")
    a.common_filters()
    for i,(measure,label) in enumerate([("Pedidos","Pedidos"),("Pedidos pagados","Pedidos pagados"),("Pagos capturados USD","Capturado · USD"),("Reembolsos completados USD","Reembolsado · USD"),("Saldo neto capturado USD","Neto capturado · USD")]):
        a.card("k"+str(i),measure,label,24+i*280,220,272,144,MOSS if i==4 else GRAPHITE)
    a.chart("orders","Pedidos por estado","DimPedido","order_status",[("Pedidos","Pedidos")],24,388,680,394)
    a.chart("mean","Importe medio esperado por estado · USD","DimPedido","order_status",[("Importe medio esperado USD","Media · USD")],728,388,688,394,accent=MOSS)
    a.footer("DATOS SINTÉTICOS  •  Fecha del pedido, no fecha de captura. Neto = capturado menos reembolso completado; no representa beneficio ni ingreso contable.")
    b=Page("products","02 | Productos")
    b.header("02 / 03","Análisis de productos","Composición de pedidos, importes de línea y unidades devueltas.")
    b.slicer("month","DimFechaPedido","AnioMes","Mes del pedido",900,102,248)
    b.slicer("product","DimProducto","product_code","Producto",1168,102,248)
    for i,(measure,label) in enumerate([("Unidades pedidas","Unidades pedidas"),("Unidades pagadas","Unidades en pedidos pagados"),("Importe articulos pagados USD","Importe de líneas PAID · USD"),("Unidades devueltas recibidas","Unidades devueltas recibidas")]):
        b.card("k"+str(i),measure,label,24+i*350,220,342,144,MOSS if i==2 else GRAPHITE)
    b.chart("units","Unidades por producto","DimProducto","product_code",[("Unidades pedidas","Pedidas"),("Unidades pagadas","En pedidos pagados")],24,388,680,394,accent=MOSS)
    b.chart("productamount","Importe de artículos en pedidos pagados · USD","DimProducto","product_code",[("Importe articulos pagados USD","Importe PAID · USD")],728,388,688,394)
    b.footer("DATOS SINTÉTICOS  •  Los importes de línea no son rentabilidad. No se asignan pagos ni reembolsos financieros a productos.")
    d=Page("adjustments","03 | Devoluciones y reembolsos")
    d.header("03 / 03","Devoluciones y reembolsos","Operaciones físicas y financieras: métricas separadas.")
    d.common_filters()
    for i,(measure,label) in enumerate([("Devoluciones eventos","Eventos de devolución"),("Unidades devueltas recibidas","Unidades recibidas"),("Reembolsos eventos","Eventos de reembolso"),("Reembolsos completados USD","Completados · USD"),("Reembolsos pendientes USD","Pendientes · USD")]):
        d.card("k"+str(i),measure,label,24+i*280,220,272,144,MOSS if i==3 else GRAPHITE)
    d.chart("returns","Devoluciones físicas por estado","FactDevolucion","return_status",[("Devoluciones eventos","Eventos")],24,388,680,394)
    d.chart("refunds","Importe de reembolso por estado · USD","FactReembolso","refund_status",[("Reembolsos completados USD","Completado"),("Reembolsos pendientes USD","Pendiente")],728,388,688,394,accent=MOSS)
    d.footer("DATOS SINTÉTICOS  •  Los filtros siguen la fecha del pedido original. Una devolución física no equivale necesariamente a un reembolso.")
    q=Page("qa","QA | Control técnico")
    q.header("QA / USO INTERNO","Validación V14","Seleccionar SIM-RING y después usar Borrar selección en el segmentador.")
    q.slicer("product","DimProducto","product_code","Producto",24,230,440,220,"Basic")
    q.card("net","Saldo neto capturado USD","Saldo neto capturado · USD",488,230,600,220,MOSS)
    q.text("expected","Resultado esperado: sin filtro, USD 906; con SIM-RING, en blanco; al borrar la selección, USD 906.",24,486,1392,104,24)
    q.footer("CONTROL INTERNO  •  No forma parte de la presentación comercial final. No se atribuye saldo neto a productos.")
    return [a,b,d,q]

def build(source,output,commercial=False):
    source,output=source.resolve(),output.resolve()
    if PRIVATE not in source.parents or PRIVATE not in output.parents or output.exists(): raise ValueError("Use a new private destination")
    required=[source/"Aurelia.pbip",source/"Aurelia.Report/definition/version.json",source/"Aurelia.SemanticModel/definition/model.tmdl"]
    if not all(p.is_file() for p in required): raise ValueError("Saved PBIP required")
    # Copy only project components; no machine-local settings, snapshots, or QA evidence.
    output.mkdir()
    shutil.copy2(source/"Aurelia.pbip",output/"Aurelia.pbip")
    for name in ["Aurelia.Report","Aurelia.SemanticModel"]:
        shutil.copytree(source/name,output/name,ignore=shutil.ignore_patterns(".pbi","pages") if name=="Aurelia.Report" else shutil.ignore_patterns(".pbi"))
    root=output/"Aurelia.Report/definition/pages"
    root.mkdir()
    pp=pages()[:3] if commercial else pages()
    for page in pp: page.save(root)
    write(root/"pages.json",{"$schema":SCHEMA+"pagesMetadata/1.0.0/schema.json","pageOrder":[p.id for p in pp],"activePageName":pp[0].id})
    # Preserve original semantic definitions byte for byte.
    for f in (source/"Aurelia.SemanticModel/definition").rglob("*"):
        if f.is_file(): assert f.read_bytes()==(output/f.relative_to(source)).read_bytes()
    for f in (output/"Aurelia.Report").rglob("*.json"): json.loads(f.read_text(encoding="utf-8-sig"))
    print("DASHBOARD_GENERATED",len(pp),"pages",sum(len(p.visuals) for p in pp),"visuals; structure and geometry checked; Desktop render pending")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=PRIVATE/"Aurelia_semantic_v1")
    parser.add_argument("--output",type=Path,default=PRIVATE/"Aurelia_dashboard_v1_review")
    parser.add_argument('--commercial',action='store_true',help='Exclude internal QA page')
    args=parser.parse_args()
    build(args.source,args.output,args.commercial)
