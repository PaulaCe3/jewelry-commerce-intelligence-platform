"""Run 16 historical DAX contexts, 11 translated-label contexts and label coverage."""
import argparse
import copy
from pathlib import Path
import validate_runtime as runtime
from build_editorial_dashboard import LABELS

def cases(locale):
    historical=runtime.cases()
    labels=LABELS[locale]
    extra=[]
    for original in historical:
        if original['id'] not in {'V02','V03','V04','V05','V06','V07','V08','V12','V13','V14','V15'}:continue
        case=copy.deepcopy(original);case['id']='LABEL_'+case['id'];case['scope']='AUTOMATIC_LABEL_FILTER'
        for table,old,new,kind in [('DimProducto','product_code','product_label','product'),('DimPedido','order_status','order_status_label','order'),('FactPago','payment_status','payment_status_label','payment'),('FactDevolucion','return_status','return_status_label','return'),('FactReembolso','refund_status','refund_status_label','refund')]:
            if f'{table}[{old}]' not in case['query']:continue
            case['query']=case['query'].replace(f'{table}[{old}]',f'{table}[{new}]')
            # Replace filter values, never ROW output aliases such as "PAID".
            for key,value in labels[kind].items():case['query']=case['query'].replace('{"'+key+'"}','{"'+value+'"}')
        if original['id']=='V15':
            for row in case['expected']:
                row['product_label']=labels['product'].get(row.pop('product_code'),'TOTAL')
            case['query']=case['query'].replace('"product_code"','"product_label"')
        extra.append(case)
    domains=[('DimProducto','product_label'),('DimPedido','order_status_label'),('FactPago','payment_status_label'),('FactDevolucion','return_status_label'),('FactReembolso','refund_status_label')]
    fields=', '.join('"'+table+'", COALESCE(COUNTROWS(FILTER('+table+', '+table+'['+col+']="Unmapped" || ISBLANK('+table+'['+col+']))),0)' for table,col in domains)
    extra.append({'id':'LABEL_DOMAINS','scope':'AUTOMATIC_LABEL_COVERAGE','query':'EVALUATE ROW('+fields+')','expected':[dict.fromkeys((t for t,_ in domains),0)]})
    return historical+extra

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('server','database','project','pbi-pid','locale'):p.add_argument('--'+arg,required=True)
    a=p.parse_args();all_cases=cases(a.locale)
    runtime.cases=lambda:all_cases
    runtime.main(a.server,a.database,Path(a.project),int(a.pbi_pid))
