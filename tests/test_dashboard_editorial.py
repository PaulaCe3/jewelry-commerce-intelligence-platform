"""Public tests of bilingual presentation; no dataset/font installation required."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools/bi'))
import build_editorial_dashboard as b
import validate_editorial as validation

class EditorialTests(unittest.TestCase):
    def test_page_names_and_no_navigation_numbers(self):
        self.assertEqual([p.name for p in b.pages('en')],['Executive Overview','Product Intelligence','Returns & Refunds'])
        for locale in b.LABELS:
            for p in b.pages(locale):self.assertFalse(p.name[:1].isdigit())

    def test_geometry_and_deterministic_generation(self):
        for locale in b.LABELS:
            with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as c:
                for root in (a,c):
                    for p in b.pages(locale):p.save(Path(root))
                left={p.relative_to(a):p.read_bytes() for p in Path(a).rglob('*.json')}
                right={p.relative_to(c):p.read_bytes() for p in Path(c).rglob('*.json')}
                self.assertEqual(left,right)

    def test_only_display_columns_bound_in_commercial_visuals(self):
        technical={'product_code','order_status','payment_status','return_status','refund_status'}
        for locale in b.LABELS:
            for p in b.pages(locale):
                for v in p.visuals:
                    for role in v['visual'].get('query',{}).get('queryState',{}).values():
                        for proj in role['projections']:
                            if 'Column' in proj['field']:self.assertNotIn(proj['field']['Column']['Property'],technical)
                    if v['visual']['visualType']=='textbox':
                        text=json.dumps(v['visual']['objects'],ensure_ascii=False)
                        for key in b.LABELS[locale]['product']:self.assertNotIn(key,text)

    def test_fonts_explicit_per_visual(self):
        for locale in b.LABELS:
            for p in b.pages(locale):
                for v in p.visuals:
                    text=json.dumps(v['visual'])
                    self.assertNotIn('Segoe UI',text);self.assertNotIn('Inter',text)
                    if v['visual']['visualType']=='cardVisual':
                        self.assertEqual(v['visual']['objects']['value'][0]['properties']['fontFamily'],b.lit('Space Grotesk'))
                        self.assertEqual(v['visual']['objects']['label'][0]['properties']['fontFamily'],b.lit('Switzer Medium'))

    def test_filters_have_height_and_clear_has_visible_fill(self):
        for p in b.pages('es'):
            for v in p.visuals:
                if v['visual']['visualType']=='slicer':self.assertGreaterEqual(v['position']['height'],96)
            reset=next(v for v in p.visuals if v['name']==b.uid(p.key+':clear'))
            fill=next(x for x in reset['visual']['objects']['fill'] if x.get('selector')=={'id':'default'})
            self.assertEqual(fill['properties']['fillColor'],b.color(b.FJORD))
            self.assertEqual(fill['properties']['transparency'],b.lit(0))
            shape=reset['visual']['objects']['shape']
            self.assertEqual(shape[1]['selector'],{'id':'default'})
            self.assertEqual(reset['visual']['objects']['icon'][1]['properties']['placement'],b.lit('left'))

    def test_labels_unique_and_contextual(self):
        for locale,groups in b.LABELS.items():
            for group in groups.values():self.assertEqual(len(group),len(set(group.values())))
        self.assertEqual(b.LABELS['es']['return']['REQUESTED'],'Solicitada')
        self.assertEqual(b.LABELS['es']['refund']['REQUESTED'],'Pendiente')

    def test_model_amendment_preserves_keys_and_financial_formula(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'tables').mkdir()
            for table,(key,_,_) in b.PRESENTATION.items():
                (root/'tables'/f'{table}.tmdl').write_text(f'table {table}\n\tcolumn {key}\n\t\tdataType: string\n\tpartition {table} = m\n\t\tsource = ExistingSource\n',encoding='utf-8')
            financial="\tmeasure 'Saldo neto capturado USD' = IF([_Contexto Pago], [Pagos capturados USD]-[Reembolsos completados USD])\n"
            guard=''.join(f"\tmeasure '{name}' = ISFILTERED({table}[original_status])\n" for name,(table,_) in b.GUARDS.items())
            (root/'tables/Medidas.tmdl').write_text('table Medidas\n'+guard+financial,encoding='utf-8')
            b.amend_model(root,'es')
            for table,(key,label,_) in b.PRESENTATION.items():
                text=(root/'tables'/f'{table}.tmdl').read_text(encoding='utf-8')
                self.assertIn(f'column {key}\n',text);self.assertIn(f'column {label} = SWITCH',text)
                self.assertIn('source = ExistingSource',text)
            text=(root/'tables/Medidas.tmdl').read_text(encoding='utf-8');self.assertIn(financial,text)
            for table,label in b.GUARDS.values():self.assertIn(f'ISFILTERED({table}[{label}])',text)
            with self.assertRaises(ValueError):b.amend_model(root,'es')

    def test_all_historical_and_label_contexts_retained(self):
        for locale in b.LABELS:
            cases=validation.cases(locale)
            self.assertEqual(len(cases),28)
            self.assertEqual([c['id'] for c in cases[:16]],[f'V{i:02}' for i in range(1,17)])
            translated=next(c for c in cases if c['id']=='LABEL_V04')
            self.assertIn('DimProducto[product_label]',translated['query'])
            self.assertEqual(translated['expected'][0]['Neto'],None)
            order=next(c for c in cases if c['id']=='LABEL_V02')
            self.assertIn('"PAID", [Pedidos pagados]',order['query'])
            self.assertIn('COALESCE(COUNTROWS',cases[-1]['query'])

    def test_no_financial_product_allocation(self):
        for locale in b.LABELS:
            text=json.dumps(b.pages(locale)[1].visuals,ensure_ascii=False)
            for name in ('Pagos capturados USD','Saldo neto capturado USD','Reembolsos completados USD'):self.assertNotIn('Medidas.'+name,text)

if __name__=='__main__':unittest.main(verbosity=2)
