"""Referencia analítica de solo lectura. NO valida ni ejecuta DAX o Power Query."""
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import sqlite3

ROOT=Path(__file__).resolve().parents[2]
BUNDLE=ROOT/'data/aurelia/runs/seed42-orders30'

def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    baseline=json.loads((ROOT/'data/aurelia/eda/seed42-orders30-v1/results.json').read_text(encoding='utf-8'))
    tables={}
    keys={'orders':['order_id'],'items':['order_id','item_no'],'products':['product_code'],
          'payments':['order_id','payment_no'],'returns':['return_id'],'refunds':['refund_id']}
    for name,cols in keys.items():
        path=BUNDLE/'exports'/f'analytics_{name}.csv'
        assert sha(path)==baseline['input_sha256'][f'exports/analytics_{name}.csv'],name
        with path.open(encoding='utf-8',newline='') as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len({tuple(r[c] for c in cols) for r in rows}),name
        assert all(r['synthetic']=='1' and r['currency']=='USD' for r in rows)
        tables[name]=rows
    orders={r['order_id'] for r in tables['orders']}
    products={r['product_code'] for r in tables['products']}
    items={(r['order_id'],r['item_no']):r['product_code'] for r in tables['items']}
    assert all(r['order_id'] in orders for name in keys if name!='products' for r in tables[name])
    assert all(r['product_code'] in products for r in tables['items'])
    assert all((r['order_id'],r['item_no']) in items for r in tables['returns'])
    expected=[
        [('orders',30),('items',70),('products',3),('payments',35),('returns',5),('refunds',7)],
        [('CANCELLED',5,42500,0,0,0),('OPEN',10,53000,0,0,0),('PAID',15,92000,92000,1400,90600)],
        [('SIM-EARRING',36,14,16000,19),('SIM-PENDANT',25,11,12000,14),('SIM-RING',74,39,64000,30)],
        [('RECEIVED',3,3,3,3),('REJECTED',1,1,0,0),('REQUESTED',1,1,0,1)],
        [('COMPLETED',5,1400,1400,0),('FAILED',1,0,0,0),('REQUESTED',1,0,200,200)],
        [('SIM-EARRING',1),('SIM-RING',2)],
        [('01-15',15,38500,1400,37100),('16-30',15,53500,0,53500)],
        [(92000,1400,90600)]
    ]
    sql=Path(__file__).with_name('REFERENCE.sql').read_text(encoding='utf-8')
    statements=[];buffer=''
    for line in sql.splitlines(keepends=True):
        buffer+=line
        if sqlite3.complete_statement(buffer):
            statements.append(buffer);buffer=''
    assert not buffer.strip() and len(statements)==len(expected)
    db=BUNDLE/'warehouse.sqlite';before=sha(db)
    assert before==baseline['input_sha256']['warehouse.sqlite']
    with closing(sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON')
        for i,(query,want) in enumerate(zip(statements,expected),1):
            assert conn.execute(query).fetchall()==want,f'Consulta {i}'
    assert sha(db)==before
    print('BI_REFERENCE_PASS queries=8 csv_hashes=6 unique_keys=6 fk_checks=passed sqlite_hash_unchanged=true')
    print('DAX_NOT_EXECUTED POWER_QUERY_NOT_EXECUTED DESKTOP_ACCEPTANCE_PENDING')

if __name__=='__main__':
    main()
