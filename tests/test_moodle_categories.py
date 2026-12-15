import tempfile
import unittest
from pathlib import Path
from docencia.cuestionarios import build_cuestionarios
from docencia.gift import parse_gift

class MoodleCategoriesTests(unittest.TestCase):
    def test_categories_and_visible_names(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bank = root / 'banco.gift'
            bank.write_text('::01-A::Texto privado{=Bien ~%-50%Mal}', encoding='utf-8')
            output = root / 'salida'
            build_cuestionarios(bank, output, title='Talleres 5-8', questions=1, models=2, html_only=True)
            import json
            manifest = json.loads((output / 'manifest.json').read_text())
            for i, model in enumerate(manifest['models'], 1):
                expected = f'$course$/top/RespuestasCuestionariosOffline/Talleres 5-8/Modelo {i:02d}'
                self.assertEqual(model['moodle_category'], expected)
                text = (output / model['files']['gift']).read_text()
                parsed = parse_gift(text)
                self.assertEqual(parsed[0]['category'], expected)
                self.assertNotIn('Texto privado', text)
                self.assertEqual(sorted(o['weight'] for o in parsed[0]['options']), [-50, 100])
                self.assertIn(f'Modelo {i:02d}', (output / model['files']['student_html']).read_text())

    def test_check_form_against_observed_order(self):
        from docencia.moodle import check_moodle
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bank = root / 'bank.gift'
            bank.write_text('::Q1::Private prompt{TRUE}\n\n::Q2::Number{#3:0.2}\n\n'
                            '::Q3::Select{~%50%red ~%50%blue ~%-100%gray}', encoding='utf-8')
            for lang, layout in [('es', 'curso-v4'), ('en', 'curso-v4'), ('es', 'flat')]:
                with self.subTest(lang=lang, layout=layout):
                    out = root / (layout + lang)
                    models = build_cuestionarios(bank, out, title='Quiz', questions=3, models=2,
                                                 language=lang, layout=layout, html_only=True)['models']
                    folder_out = out if layout == 'flat' else out / '_datos_internos'
                    path = folder_out / 'manifest.json'
                    result = check_moodle(path, 'B')
                    self.assertFalse(result['order_checked'])
                    self.assertFalse(result['moodle_verified'])
                    self.assertEqual(result['category'], models[1]['moodle_category'])
                    self.assertNotIn('Private prompt', str(result))
                    expected = ['B-P001', 'B-P002', 'B-P003']
                    self.assertEqual([s['reference'] for s in result['slots']], expected)
                    self.assertEqual(check_moodle(path, 'B', expected)['status'], 'ok')
                    for order in (expected[::-1], expected[:2], expected + ['B-P004'],
                                  ['B-P001'] * 3, ['A-P001', *expected[1:]]):
                        report = check_moodle(path, 'B', order)
                        self.assertEqual(report['status'], 'mismatch')
                        self.assertTrue(report['differences'])
                    if layout != 'flat':
                        guide = out / ('LEEME.md' if lang == 'es' else 'README.md')
                        instructions = guide.read_text(encoding='utf-8')
                        self.assertIn('`B-P001` → `B-P002` → `B-P003`', instructions)
                        self.assertIn('paso a paso' if lang == 'es' else 'step-by-step', instructions)
                        self.assertNotRegex(instructions.lower(), 'navegador|browser')
                    gift = folder_out / models[1]['files']['gift']
                    gift.write_text(gift.read_text(encoding='utf-8').replace('B-P001', 'A-P001'), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        check_moodle(path, 'B')
                    (folder_out / 'source/bank.gift').write_text('changed', encoding='utf-8')
                    with self.assertRaises(ValueError):
                        check_moodle(path, 'A')
