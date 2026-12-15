"""Tests for grammar, evaluation and command-line behavior."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml
from lark.exceptions import LarkError

from src.compiler import compile_config


class CompilerTests(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(compile_config('.5'), 0.5)
        self.assertEqual(compile_config('12.25'), 12.25)

    def test_string(self):
        self.assertEqual(compile_config('"Привет #|"'), 'Привет #|')

    def test_comments(self):
        self.assertEqual(compile_config("' hi\n|# a\nb #| .5"), 0.5)

    def test_nested_dictionary(self):
        self.assertEqual(compile_config('{_a={b=.5},c="x",}'),
                         {'_a': {'b': 0.5}, 'c': 'x'})
        self.assertEqual(compile_config('{}'), {})

    def test_constants(self):
        self.assertEqual(compile_config('a is 2.0 b is @(+ a 1) @(b)'), 3)
        self.assertEqual(compile_config('a is "x" {b=@(a)}'), {'b': 'x'})
        self.assertEqual(compile_config('a is {}'), {'a': {}})

    def test_operations(self):
        cases = {'@(+ 2 3)': 5, '@(- 2 3)': -1, '@(* 2 3)': 6,
                 '@(mod 7 3)': 1, '@(min 7 3 2)': 2,
                 '@(+ @(* 2 3) 1)': 7}
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(compile_config(source), expected)

    def test_syntax_errors(self):
        for source in ('1', '{A=.5}', '{a=.5 b=.6}', '"x', '|# x',
                       '@(+ 1)', '{a=1.}', '@(/ 1 2)'):
            with self.subTest(source=source):
                with self.assertRaises(LarkError):
                    compile_config(source)

    def test_semantic_errors(self):
        for source in ('@(missing)', '@(mod 1 0)', '@(+ "x" 1)',
                       'a is .1 a is .2', '{a=.1,a=.2}'):
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    compile_config(source)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'result.yaml'
            command = [sys.executable, '-m', 'src.main', '-o', str(path)]
            result = subprocess.run(command, input='{a=.5}', text=True,
                                    capture_output=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(yaml.safe_load(path.read_text()), {'a': .5})
            result = subprocess.run(command, input='{', text=True,
                                    capture_output=True, check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('Ошибка', result.stderr)

    def test_examples(self):
        for path in Path('examples').glob('*.cfg'):
            expected = yaml.safe_load(path.with_suffix('.yaml').read_text())
            self.assertEqual(compile_config(path.read_text()), expected)
