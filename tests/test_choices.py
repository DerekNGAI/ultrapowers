import json
from pathlib import Path
import runpy
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/ultrapowers-build/scripts/choices.py'
resolve = runpy.run_path(str(SCRIPT))['resolve']


class Choices(unittest.TestCase):
    def setUp(self):
        self.installed = ['codex', 'grok', 'claude', 'antigravity', 'other']
        self.settings = patch.object(Path, 'read_text', side_effect=FileNotFoundError)
        self.read = self.settings.start()
        self.addCleanup(self.settings.stop)

    def orca(self, *args):
        if args == ('agent', 'installed'):
            return {'agents': [{'id': agent} for agent in self.installed]}
        self.assertEqual(args, ('agent', 'models', '--agent', 'claude'))
        return {'models': [{'id': 'one', 'efforts': [{'value': 'high'}]}, {'id': 'two', 'efforts': None}]}

    def test_defaults(self):
        for role in ('plan', 'build', 'review'):
            self.assertEqual(resolve(role, 'codex', {}, {}, None, self.orca), {'agent': 'codex'})

    def test_layers(self):
        saved = dict(agent='claude', model='one', effort='high')
        self.read.side_effect = None
        self.read.return_value = json.dumps({'review': saved})
        for page, request, expected in [
            ({}, {}, saved),
            ({'model': 'two'}, {}, dict(agent='claude', model='two')),
            ({'agent': 'grok'}, {'agent': 'codex'}, dict(agent='codex')),
            ({'agent': 'claude'}, {'model': 'one'}, saved),
        ]:
            with self.subTest(page=page, request=request):
                self.assertEqual(resolve('review', 'codex', {'review': page},
                                         {'review': request}, None, self.orca), expected)

    def test_invalid(self):
        for choice in [dict(agent='missing'), dict(effort='high'), dict(model='unknown'),
                       dict(model='one', effort='max'), dict(model='two', effort='high'),
                       dict(modle='one'), dict(model=None), 'claude']:
            with self.subTest(choice=choice), self.assertRaises(ValueError):
                resolve('plan', 'claude', {}, {'plan': choice}, None, self.orca)

    def test_independent_tester(self):
        for expected in ('antigravity', 'grok'):
            self.assertEqual(resolve('test', 'codex', {}, {}, 'claude', self.orca),
                             {'agent': expected})
            self.installed.remove(expected)
        with self.assertRaises(ValueError):
            resolve('test', 'codex', {}, {}, 'claude', self.orca)

    def test_no_substitution(self):
        for agent in ('codex', 'claude', 'other', 'missing'):
            with self.subTest(agent=agent), self.assertRaises(ValueError):
                resolve('test', 'codex', {}, {'test': {'agent': agent}}, 'claude', self.orca)


if __name__ == '__main__':
    unittest.main()
