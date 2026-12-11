import unittest
from v41 import Terminal
class ArithmeticTests(unittest.TestCase):
    def run_program(self,s,keys=''):
        t=Terminal(s,0x500,keys)
        self.assertEqual(t.run(limit=100000),'monitor')
        return t,[x for x in ''.join(t.out).replace('\x0c','').splitlines() if x]
    def divide(self,a,b):
        return self.run_program('C:A=\x1b'+chr(a)+'/\x1b'+chr(b)+'\nT:#A\nE:')
    def test_exact(self):
        t,lines=self.divide(0x24,0x06);self.assertEqual(lines,['04']);self.assertEqual(t.mem[0x19],0)
    def test_remainder(self):
        t,lines=self.divide(0x25,0x04);self.assertEqual(lines,['06']);self.assertEqual(t.mem[0x19],1)
    def test_decimal(self):
        t,lines=self.run_program('A:#A\nA:#B\nC:C=A/B\nT:#C\nE:','9901');self.assertEqual(lines,['99'])
    def test_small(self):
        t,lines=self.divide(0x03,0x04);self.assertEqual(lines,['00']);self.assertEqual(t.mem[0x19],3)
    def test_zero(self):
        t,lines=self.divide(0x00,0x04);self.assertEqual(lines,['00'])
    def test_zero_divisor(self):
        t,lines=self.divide(0x03,0x00);self.assertEqual(lines,['DIVISION BY ZERO'])
    def test_variable_operands(self):
        t,lines=self.run_program('A:#A\nA:#B\nC:C=A/B\nT:#C\nE:','2406')
        self.assertEqual(lines,['04'])
if __name__=='__main__':unittest.main()
