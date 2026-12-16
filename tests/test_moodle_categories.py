import json
import tempfile
import unittest
from pathlib import Path
from docencia.cuestionarios import build_cuestionarios, obfuscated_gift
from docencia.moodle import check_moodle
from docencia.gift import parse_gift

class MoodleCategoriesTests(unittest.TestCase):
    def test_categories_and_visible_names(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bank = root / 'banco.gift'
            bank.write_text('::01-A::Texto privado{=Bien ~%-50%Mal}', encoding='utf-8')
            output = root / 'salida'
            build_cuestionarios(bank, output, title='Talleres 5-8', questions=1, models=4, html_only=True)
            manifest = json.loads((output / 'manifest.json').read_text())
            self.assertEqual(list(output.glob('*.gift')), [output / 'moodle.gift'])
            text = (output / 'moodle.gift').read_text(encoding='utf-8')
            self.assertEqual(text.count('$CATEGORY:'), 4)
            self.assertEqual(text.count('\n\n$CATEGORY:'), 3)
            items = parse_gift(text)
            self.assertEqual([q['id'] for q in items], ['A-P001', 'B-P001', 'C-P001', 'D-P001'])
            for i, model in enumerate(manifest['models'], 1):
                expected = f'$course$/top/RespuestasCuestionariosOffline/Talleres 5-8/Modelo {i:02d}'
                self.assertEqual(model['moodle_category'], expected)
                self.assertEqual(model['files']['gift'], 'moodle.gift')
                self.assertEqual(items[i-1]['category'], expected)
                self.assertNotIn('Texto privado', text)
                self.assertEqual(sorted(o['weight'] for o in items[i-1]['options']), [-50, 100])
                self.assertIn(f'Modelo {i:02d}', (output / model['files']['student_html']).read_text())

    def test_shared_file_integrity_and_previously_issued_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            bank = root / 'bank.gift'
            bank.write_text('::Q1::Private prompt{TRUE}', encoding='utf-8')
            out = root / 'quiz'
            manifest = build_cuestionarios(bank, out, questions=1, models=2, html_only=True)
            path = out / 'manifest.json'
            gift = out / 'moodle.gift'
            original = gift.read_text(encoding='utf-8')
            for invalid in [original.replace('B-P001', 'B-P002'),
                            original.replace('Modelo 02', 'Modelo 01'),
                            original.split('\n\n$CATEGORY:')[0], original + original]:
                gift.write_text(invalid, encoding='utf-8')
                with self.assertRaises(ValueError):
                    check_moodle(path, 'A')
            for model in manifest['models']:
                target = out / f"modelo-{model['id']}.gift"
                model['files']['gift'] = target.name
                target.write_text(obfuscated_gift(model), encoding='utf-8')
            path.write_text(json.dumps(manifest), encoding='utf-8')
            for letter in 'AB':
                self.assertEqual(check_moodle(path, letter)['status'], 'ok')

    def test_check_form_against_observed_order(self):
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
                    self.assertEqual(len({m['files']['gift'] for m in models}), 1)
                    result = check_moodle(path, 'B')
                    self.assertEqual(result['gift'], 'moodle.gift')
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
                        self.assertEqual(instructions.count('/moodle.gift)'), 1)
                        self.assertNotRegex(instructions.lower(), 'navegador|browser')
                    gift = folder_out / models[1]['files']['gift']
                    gift.write_text(gift.read_text(encoding='utf-8').replace('B-P001', 'A-P001'), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        check_moodle(path, 'B')
                    (folder_out / 'source/bank.gift').write_text('changed', encoding='utf-8')
                    with self.assertRaises(ValueError):
                        check_moodle(path, 'A')
