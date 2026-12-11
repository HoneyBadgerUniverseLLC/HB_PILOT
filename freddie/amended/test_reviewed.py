import unittest
from reviewed_terminal import Terminal
class ReviewTests(unittest.TestCase):
    def execute(self,source,keys='',entry=0x500):
        t=Terminal(source,entry,keys)
        self.assertEqual(t.run(limit=50000),'monitor')
        return ''.join(t.out)
    def lines(self,source,keys=''):
        return [x for x in self.execute(source,keys).replace('\x0c','').splitlines() if x]
    def test_text(self): self.assertEqual(self.lines('T:ONE\nT:TWO\nE:'),['ONE','TWO'])
    def test_yes(self): self.assertEqual(self.lines('A:\nM:YES,\nY:T:OK\nN:T:NO\nE:','YES\r'),['OK'])
    def test_no(self): self.assertEqual(self.lines('A:\nM:YES,\nY:T:OK\nN:T:NO\nE:','NO\r'),['NO'])
    def test_alternative(self): self.assertEqual(self.lines('A:\nM:ONE,TWO\nY:T:OK\nN:T:NO\nE:','TWO\r'),['OK'])
    def test_counter(self): self.assertEqual(self.lines('Z:A\nB:A\nT:#A\nE:'),['01'])
    def test_add(self): self.assertEqual(self.lines('C:A=\x1b\x03+\x1b\x04\nT:#A\nE:'),['07'])
    def test_subtract(self): self.assertEqual(self.lines('C:A=\x1b\x09-\x1b\x04\nT:#A\nE:'),['05'])
    def test_multiply(self): self.assertEqual(self.lines('C:A=\x1b\x03*\x1b\x04\nT:#A\nE:'),['12'])
    def test_multiply_zero(self): self.assertEqual(self.lines('C:A=\x1b\x03*\x1b\x00\nT:#A\nE:'),['00'])
    def test_multiply_decimal(self): self.assertEqual(self.lines('C:A=\x1b\x02*\x1b\x12\nT:#A\nE:'),['24'])
    def test_subroutine(self): self.assertEqual(self.lines('U:A\nT:BACK\nE:\n%A:T:SUB\nR:'),['SUB','BACK'])
    def test_no_end(self): self.assertEqual(self.lines('T:LAST'),['LAST'])
    def test_editor(self): self.assertIn('HELLO 1981',self.execute('','IT:HELLO 1981\rIE:\rBP',0x200))
    def test_return_underflow(self):
        with self.assertRaisesRegex(RuntimeError,'without USE'):self.execute('R:')
if __name__=='__main__': unittest.main()
