"""Create an independent v3 project with explicit binary source boundaries.

No data, DAX, relationships, table definitions or report visuals are rewritten.
Only the shared M parser/staging expressions and query display order change.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import uuid

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {'Orders':'analytics_orders','Items':'analytics_items','Products':'analytics_products',
           'Payments':'analytics_payments','Returns':'analytics_returns','Refunds':'analytics_refunds'}
SIGNATURE = '(name as text, expected as list, integers as list, stamps as list) as table =>'
ACCESS = 'Raw = Csv.Document(File.Contents(pExportFolder & "/" & name & ".csv"),'


def isolate(expressions):
    if expressions.count(SIGNATURE)!=1 or expressions.count(ACCESS)!=1:
        raise ValueError('Expected unmodified v3 parser; unknown or already patched contract')
    if 'expression srcAurelia ' in expressions:
        raise ValueError('Consolidated source already exists')
    result=expressions.replace(SIGNATURE,'(content as binary, name as text, expected as list, integers as list, stamps as list) as table =>')
    result=result.replace(ACCESS,'Raw = Csv.Document(content,')
    fields=[]
    for suffix,filename in SOURCES.items():
        marker=f'expression stg{suffix} = fnRead("{filename}",'
        if result.count(marker)!=1:
            raise ValueError('Expected exactly one staging call: '+suffix)
        start=result.index(marker);end=result.index('\n',start)
        line=result[start:end]
        tail=line.split('fnRead(',1)[1]
        fields.append(f'\t\t    {suffix} = Read({tail}')
        result=result[:start]+f'expression stg{suffix} = srcAurelia[{suffix}]'+result[end:]
    source=(
        'expression srcAurelia =\n'
        '\t\tlet\n'
        '\t\t    Files = Folder.Contents(pExportFolder),\n'
        '\t\t    Read = (name as text, expected as list, integers as list, stamps as list) as table =>\n'
        '\t\t        let\n'
        '\t\t            Match = Table.SelectRows(Files, each [Name] = name & ".csv" and [Attributes]?[Hidden]? <> true),\n'
        '\t\t            Content = if Table.RowCount(Match) = 1 then Match{0}[Content] else error "Archivo fuente ausente o duplicado"\n'
        '\t\t        in fnRead(Content, name, expected, integers, stamps)\n'
        '\t\tin [\n'+',\n'.join(fields)+'\n\t\t]\n'
        f'\tlineageTag: {uuid.uuid5(uuid.NAMESPACE_URL,"PLATHEL/Aurelia/V16/source")}\n\n'
    )
    first='expression stgOrders = srcAurelia[Orders]'
    result=result.replace(first,source+first,1)
    if result.count('Folder.Contents(')!=1 or 'File.Contents(' in result:
        raise ValueError('Expected one protected folder source and no direct file sources')
    return result


def query_order(model):
    pattern=r'(?m)^(annotation PBI_QueryOrder = )(\[[^\n]*\])$'
    found=re.search(pattern,model)
    if not found:raise ValueError('Missing v3 query order')
    names=json.loads(found[2]);raw=['srcAurelia']
    if any(n in names for n in raw):raise ValueError('Already patched order')
    at=names.index('fnRead')+1
    return model[:found.start(2)]+json.dumps(names[:at]+raw+names[at:],ensure_ascii=False,separators=(',',':'))+model[found.end(2):]


def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def create(source,output):
    source=Path(source).resolve();output=Path(output).resolve();area=ROOT/'data/aurelia/bi'
    if area not in source.parents or area not in output.parents:
        raise ValueError('Source and new destination must be under private BI area')
    if output.exists() or source in output.parents:
        raise FileExistsError('Independent new destination required')
    definition=Path('Aurelia.SemanticModel/definition')
    expressions=source/definition/'expressions.tmdl';model=source/definition/'model.tmdl'
    patched=isolate(expressions.read_text(encoding='utf-8'))
    order=query_order(model.read_text(encoding='utf-8'))
    if not (source/'Aurelia.pbip').is_file():raise ValueError('Missing project')
    # Validate before any copy; never bring an old in-memory model/cache across.
    shutil.copytree(source,output,ignore=shutil.ignore_patterns('.pbi','qa','__pycache__'))
    (output/definition/'expressions.tmdl').write_text(patched,encoding='utf-8')
    (output/definition/'model.tmdl').write_text(order,encoding='utf-8')
    allowed={definition/'expressions.tmdl',definition/'model.tmdl'}
    for path in output.rglob('*'):
        if path.is_file() and path.relative_to(output) not in allowed:
            if digest(path)!=digest(source/path.relative_to(output)):
                raise ValueError('Unexpected copy difference')
    (output/'qa').mkdir()
    proof={'scope':'Single protected folder source only; Desktop cycle NOT executed by this tool',
           'changed_files':sorted(p.as_posix() for p in allowed),
           'new_binary_queries':['srcAurelia'],
           'report_definition_hashes':{p.relative_to(source).as_posix():digest(p) for p in (source/'Aurelia.Report').rglob('*') if p.is_file() and '.pbi' not in p.parts},
           'original_definition_hashes':{p.relative_to(source).as_posix():digest(p) for p in (source/definition).rglob('*') if p.is_file()}}
    (output/'qa/source_isolation.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
    print('V16_SINGLE_SOURCE_CREATED; Desktop Save/Reopen/Refresh NOT yet validated')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();create(a.source,a.output)
