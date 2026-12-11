import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import naming

spec = importlib.util.spec_from_file_location('feedback', Path(__file__).with_name('feedback-themes.py'))
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class Smoke(unittest.TestCase):
    def test_sample_has_no_template_edges(self):
        from check_sample import check
        rows = json.loads((Path(__file__).with_name('samples')/'feedback.json').read_text())
        self.assertEqual(len(rows), 300)
        self.assertEqual(check(rows), [])
        self.assertEqual(len({r['id'] for r in rows}), 300)

    def test_repeated_template_suffix_is_rejected(self):
        from check_sample import check
        rows = [{'text': f'Concern number {i}. This was my weekend order.'} for i in range(4)]
        self.assertTrue(any('Repeated suffix' in e for e in check(rows)))

    def setUp(self):
        self.rows = [{'text': f'{theme} complaint {i}'} for theme in ['late delivery', 'high price', 'missing food'] for i in range(3)]
        self.vectors = np.repeat(np.eye(3), 3, axis=0)

    def test_three_separable_groups_keep_examples(self):
        groups, labels, _ = m.run(self.rows, 3, lambda _: self.vectors, lambda _: dict(name='Test group', model='mock', ms=0))
        self.assertEqual([g['size'] for g in groups], [3, 3, 3])
        self.assertTrue(all(len(g['examples']) == 3 for g in groups))
        self.assertEqual(len(set(labels[:3])), 1)
        self.assertNotEqual(labels[0], labels[3])

    def cli(self, *flags):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp)/'input.json'
            source.write_text(json.dumps(self.rows))
            with patch.object(m, 'embed', side_effect=lambda texts, _: np.array([self.vectors[next(i for i,r in enumerate(self.rows) if r['text']==t)] for t in texts])), contextlib.redirect_stdout(io.StringIO()) as output:
                m.main(['--input', str(source), '--groups', '3', *flags])
            return output.getvalue()

    def test_no_names_never_calls_llm(self):
        with patch.object(m, 'model_call', side_effect=AssertionError('No LLM may be called')), patch.object(m, 'HobbyNamer', side_effect=AssertionError('No local LLM may load')):
            output = self.cli('--no-names')
        self.assertEqual(output.count('no LLM'), 3)
        self.assertEqual(len(output.splitlines()), 13)
        self.assertIn('late delivery complaint 0', output)

    def test_default_uses_public_qwen_endpoint(self):
        with patch.dict(m.os.environ, {}, clear=True), patch.object(m, 'model_call', return_value=dict(name='Public names', model='qwen', ms=0)) as call:
            self.cli()
        self.assertEqual(call.call_count, 3)
        self.assertEqual(call.call_args.args[1:], ('http://127.0.0.1:8080/v1/chat/completions', 'qwen2.5-3b'))

    def test_public_1b_dispatch_and_true_header(self):
        with patch.object(m, 'HobbyNamer') as backend, patch.object(m, 'model_call', side_effect=AssertionError('No HTTP for public 1B')):
            backend.return_value.return_value = dict(name='Local name', model='hobbylm-1b', ms=0)
            output = self.cli('--llm', 'hobbylm-1b', '--sample', '6')
        backend.assert_called_once_with()
        self.assertEqual(backend.return_value.call_count, 3)
        self.assertTrue(output.startswith('HobbyLM-Embed 140M + HobbyLM-1B'))
        self.assertIn('first run downloads', output)

    def test_public_1b_loads_pinned_trusted_float32_cpu_model(self):
        import torch
        with patch('transformers.AutoTokenizer.from_pretrained') as codec, patch('transformers.AutoModelForCausalLM.from_pretrained') as load:
            naming.HobbyNamer()
        self.assertEqual(load.call_args.args, ('harims95/hobbylm-1B-instruct',))
        self.assertTrue(load.call_args.kwargs['trust_remote_code'])
        self.assertEqual(load.call_args.kwargs['torch_dtype'], torch.float32)
        self.assertEqual(load.call_args.kwargs['revision'], '0506eed260c353a259712705fa2eb11662f1f0ac')
        load.return_value.to.assert_called_once_with('cpu')
        codec.assert_called_once()

    def test_sample_prices_are_us_and_not_old_templates(self):
        folder = Path(__file__).parent
        source = (folder/'samples/feedback.json').read_text()
        published = '\n'.join(path.read_text() for path in folder.rglob('*')
                              if path.is_file() and '__pycache__' not in path.parts
                              and path.name != Path(__file__).name)
        for stale in ['\u20b9', 'takeaway', 'Biryani Express', 'weekend order']:
            self.assertNotIn(stale, published)
        self.assertIn('$11.99', source)

    def test_singleton_does_not_send_invalid_naming_request(self):
        with patch.object(m, 'model_call', side_effect=AssertionError('No singleton naming')):
            groups, _, _ = m.run(self.rows[:3], 3, lambda _: np.eye(3), m.model_call)
        self.assertTrue(all(g['model'] == 'none' and g['size'] == 1 for g in groups))

    def test_naming_client_uses_stock_chat_endpoint_without_repair(self):
        response = io.BytesIO(json.dumps({'choices': [{'message': {'content': 'Price-too-high'}}]}).encode())
        with patch.object(naming.urllib.request, 'urlopen', return_value=response) as call:
            result = naming.model_call(['The fee is steep.', 'Not affordable.'], 'http://localhost:8080/v1/chat/completions')
        self.assertEqual(result['name'], 'Price-too-high')
        payload = json.loads(call.call_args.args[0].data)
        self.assertNotIn('grammar', payload)
        self.assertEqual(payload['max_tokens'], 16)
        self.assertEqual(payload['temperature'], 0)
        self.assertEqual(call.call_args.kwargs['timeout'], 60)


if __name__ == '__main__':
    unittest.main()
