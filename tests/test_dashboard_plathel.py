"""Public structural checks; do not claim these replace Desktop review."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/bi'))
import build_plathel_dashboard as dashboard


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.pages = dashboard.pages()

    def test_three_pages_without_qa(self):
        self.assertEqual([p.key for p in self.pages], ['executive', 'products', 'adjustments'])

    def test_geometry_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            for page in self.pages:
                page.save(Path(folder))  # bounds, uniqueness and pairwise non-overlap
                for v in page.visuals:
                    path = Path(folder) / page.id / 'visuals' / v['name'] / 'visual.json'
                    self.assertEqual(json.loads(path.read_text(encoding='utf-8')), v)

    def test_repeatable_presentation_bytes(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for root in (a, b):
                for page in dashboard.pages(): page.save(Path(root))
            left = {p.relative_to(a): p.read_bytes() for p in Path(a).rglob('*.json')}
            right = {p.relative_to(b): p.read_bytes() for p in Path(b).rglob('*.json')}
            self.assertEqual(left, right)

    def test_navigation_and_clear_actions(self):
        ids = {p.id for p in self.pages}
        for page in self.pages:
            actions = [v['visual']['visualContainerObjects']['visualLink'][0]['properties']
                       for v in page.visuals if v['visual']['visualType'] == 'actionButton']
            targets = {a['navigationSection']['expr']['Literal']['Value'].strip("'")
                       for a in actions if 'navigationSection' in a}
            self.assertEqual(targets, ids - {page.id})
            self.assertEqual(sum(a['type'] == dashboard.lit('ClearAllSlicers') for a in actions), 1)

    def test_product_page_has_no_financial_allocation(self):
        content = json.dumps(self.pages[1].visuals, ensure_ascii=False)
        for forbidden in ('Pagos capturados USD', 'Saldo neto capturado USD', 'Reembolsos completados USD'):
            self.assertNotIn('Medidas.' + forbidden, content)
        self.assertIn('SIM-EARRING', content)
        self.assertIn('SIM-PENDANT', content)
        self.assertIn('SIM-RING', content)

    def test_cards_are_dynamic_and_explicitly_filled(self):
        for page in self.pages:
            for v in page.visuals:
                visual = v['visual']
                if visual['visualType'] != 'cardVisual': continue
                query = visual['query']['queryState']['Data']['projections']
                self.assertEqual(len(query), 1)
                self.assertIn('Measure', query[0]['field'])
                self.assertEqual(visual['objects']['fillCustom'][0]['selector'], {'id': 'default'})

    def test_local_status_filters_do_not_cross_regions(self):
        page = self.pages[2]
        with tempfile.TemporaryDirectory() as folder:
            page.save(Path(folder))
            obj = json.loads((Path(folder) / page.id / 'page.json').read_text(encoding='utf-8'))
        for source, target in [('return-status', 'completed'), ('refund-status', 'received-units')]:
            matches = [i for i in obj['visualInteractions']
                       if i['source'] == dashboard.uid(page.key + ':' + source)
                       and i['target'] == dashboard.uid(page.key + ':' + target)]
            self.assertEqual(matches, [{'source': dashboard.uid(page.key + ':' + source),
                                       'target': dashboard.uid(page.key + ':' + target), 'type': 'NoFilter'}])

    def test_theme_uses_documented_palette(self):
        theme = json.loads((ROOT / 'themes/PLATHEL_Mineral_Mar.json').read_text(encoding='utf-8'))
        self.assertEqual(theme['background'], '#EEEFEF')
        self.assertEqual(theme['foreground'], '#141616')
        self.assertEqual(theme['tableAccent'], '#3E5862')
        self.assertEqual(theme['good'], '#657B56')
        self.assertEqual(theme['dataColors'][:2], ['#3E5862', '#657B56'])
        self.assertNotIn('#4F5948', json.dumps(theme))
        self.assertNotIn('#52664B', json.dumps(theme))

    def test_both_accents_present_on_every_page(self):
        for page in self.pages:
            content = json.dumps(page.visuals)
            self.assertIn('#3E5862', content)
            self.assertIn('#657B56', content)
            active = next(v['visual'] for v in page.visuals
                          if v['name'] == dashboard.uid(page.key + ':nav-' + page.key))
            self.assertEqual(active['visualType'], 'textbox')
            self.assertEqual(active['visualContainerObjects']['background'][0]['properties']['color'],
                             dashboard.color('#3E5862'))

    def test_color_roles_preserve_financial_and_completed_distinction(self):
        self.assertEqual(dashboard.METRIC_COLORS['Pagos capturados USD'], '#3E5862')
        self.assertEqual(dashboard.METRIC_COLORS['Reembolsos pendientes USD'], '#3E5862')
        for measure in ('Pedidos pagados', 'Unidades pagadas', 'Unidades devueltas recibidas',
                        'Reembolsos completados USD'):
            self.assertEqual(dashboard.METRIC_COLORS[measure], '#657B56')
        hero = next(v['visual'] for v in self.pages[0].visuals
                    if v['name'] == dashboard.uid('executive:net'))
        self.assertEqual(hero['objects']['fillCustom'][0]['properties']['fillColor'],
                         dashboard.color('#141616'))

    def test_contrast_for_actual_text_and_chart_uses(self):
        def luminance(value):
            rgb = [int(value[i:i+2], 16) / 255 for i in (1, 3, 5)]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
            return sum(v * w for v, w in zip(linear, (.2126, .7152, .0722)))
        def contrast(a, b):
            lo, hi = sorted((luminance(a), luminance(b)))
            return (hi + .05) / (lo + .05)
        self.assertGreaterEqual(contrast('#3E5862', '#EEEFEF'), 4.5)
        self.assertGreaterEqual(contrast('#657B56', '#EEEFEF'), 3)
        self.assertGreaterEqual(contrast('#EEEFEF', '#141616'), 4.5)
        self.assertGreaterEqual(contrast('#404245', '#D1D3D3'), 4.5)
        for page in self.pages:
            for container in page.visuals:
                visual = container['visual']
                if visual['visualType'] == 'textbox':
                    for paragraph in visual['objects']['general'][0]['properties']['paragraphs']:
                        for run in paragraph['textRuns']:
                            self.assertNotEqual(run['textStyle']['color'], '#657B56')
                if visual['visualType'] == 'cardVisual':
                    value = visual['objects']['value'][0]['properties']
                    if value['fontColor'] == dashboard.color('#657B56'):
                        self.assertGreaterEqual(float(value['fontSize']['expr']['Literal']['Value'][:-1]), 18)

    def test_multiseries_charts_have_labels_and_legends(self):
        for page in self.pages:
            for container in page.visuals:
                visual = container['visual']
                series = visual.get('query', {}).get('queryState', {}).get('Y', {}).get('projections', [])
                if len(series) < 2: continue
                self.assertTrue(all(p.get('displayName') for p in series))
                self.assertEqual(visual['objects']['legend'][0]['properties']['show'], dashboard.lit(True))
                self.assertEqual(visual['objects']['labels'][0]['properties']['show'], dashboard.lit(True))

    def test_existing_destination_is_rejected_without_writes(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(dashboard, 'PRIVATE', Path(folder).parent):
            sentinel = Path(folder) / 'sentinel'
            sentinel.write_text('unchanged', encoding='utf-8')
            with self.assertRaises(ValueError):
                dashboard.build(dashboard.PRIVATE / 'missing-source', Path(folder), Path('missing-manual'))
            self.assertEqual(sentinel.read_text(encoding='utf-8'), 'unchanged')


if __name__ == '__main__':
    unittest.main(verbosity=2)
