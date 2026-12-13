import random
import unittest
from pilot import Machine, PilotError

class ModernTests(unittest.TestCase):
    def run_program(self, source):
        machine = Machine(source, rng=random.Random(42))
        machine.run()
        return machine.variables

    def test_precedence(self):
        self.assertEqual(self.run_program('C:N=2+3*4')['N'], 14)

    def test_parentheses(self):
        self.assertEqual(self.run_program('C:N=-(2+3)*4')['N'], -20)

    def test_division(self):
        self.assertEqual(self.run_program('C:N=20/3/2')['N'], 3)

    def test_invalid_expression(self):
        for expr in ('1/0', '(1+2', '1 2', '2**3', 'foo(1)', ''):
            with self.subTest(expr=expr), self.assertRaises(PilotError):
                self.run_program('C:N='+expr)

    def test_random(self):
        self.assertEqual(self.run_program('Q:N=10')['N'], 1)

    def test_random_bounds(self):
        for bound in ('0', '-1'):
            with self.assertRaises(PilotError):
                self.run_program('Q:N='+bound)

    def test_string(self):
        self.assertEqual(self.run_program('S:A=HELLO')['A'], 'HELLO')

    def test_limit(self):
        with self.assertRaisesRegex(PilotError, 'Execution limit'):
            Machine('%LOOP:J:LOOP', max_steps=5).run()

    def test_comparison(self):
        m = Machine('X:2+3=10/2')
        m.run()
        self.assertTrue(m.matched)

    def test_legacy_rejects_extensions(self):
        for code in ('Q:N=5', 'S:N=X', 'C:N=2+3'):
            with self.assertRaises(PilotError):
                Machine(code, legacy=True).run()

    def test_eof(self):
        def eof(prompt):
            raise EOFError
        with self.assertRaisesRegex(PilotError, 'Line 1: End of input'):
            Machine('A:', read=eof).run()

    def test_nested_condition(self):
        self.assertEqual(self.run_program('X:1=1\nY:Y:S:N=OK')['N'], 'OK')
