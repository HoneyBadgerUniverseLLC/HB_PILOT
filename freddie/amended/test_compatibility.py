"""Compare only documented behavior, not unqualified machine-level semantics."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'honey_badger'))
from pilot import Machine
from terminal import Terminal

class CompatibilityTests(unittest.TestCase):
    def compare(self, source, answer=''):
        old = Terminal(source, 0x500, answer + '\r' if answer else '')
        self.assertEqual(old.run(), 'monitor')
        output = []
        Machine(source, output.append, lambda _: answer, legacy=True).run()
        historic = ''.join(old.out).replace('\x0c', '').splitlines()
        self.assertEqual([x for x in historic if x], [x for x in output if x])

    def test_text(self):
        self.compare('T:HELLO\nT:1981\nE:')

    def test_accept(self):
        self.compare('T:NAME?\nA:\nT:THANKS\nE:', 'JAMES')

    def test_jump(self):
        self.compare('J:A\nT:SKIP\n%A:T:OK\nE:')

    def test_counter_flow(self):
        self.compare('Z:A\nB:A\nT:COUNTED\nE:')
