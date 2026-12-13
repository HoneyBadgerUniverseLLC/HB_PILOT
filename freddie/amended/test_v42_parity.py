"""Differential tests against actual emulated 6502 V4.2 routines."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'honey_badger'))
from freddie import FreddieMachine
from v42 import Terminal

class ParityTests(unittest.TestCase):
    def compare(self, source, inputs=(), keys=None, seed=165):
        old=Terminal(source,0x500,keys if keys is not None else ''.join(x+'\r' for x in inputs),seed=seed)
        self.assertEqual(old.run(limit=200000),'monitor')
        out=[]
        replies=iter(inputs)
        new=FreddieMachine(source,out.append,lambda _:next(replies),seed=seed)
        new.run()
        historic=''.join(old.out).replace('\x0c','').splitlines()
        self.assertEqual([s for s in historic if s],[s for s in out if s])
        return new,old

    def test_demo(self):
        self.compare((Path(__file__).parent/'restored/v42_demo.pilot').read_text(),
                     ('FREDDIE','24'),keys='FREDDIE\r24')

    def test_string(self):
        self.compare('A:$A\nA:$Z\nT:$A/$Z\nE:',('HELLO','WORLD'))

    def test_string_bounds(self):
        self.compare('A:$A\nT:$A\nE:',('12345678901234567890',))

    def test_backspace(self):
        self.compare('A:$A\nT:$A\nE:',('\x08AB\x08C',))

    def test_counter_wrap(self):
        self.compare('A:#A\nB:A\nT:#A\nZ:A\nT:#A\nE:',('99',),keys='99')

    def test_arithmetic(self):
        for op,a,b in [('+',99,2),('-',3,9),('*',12,12),('/',25,4)]:
            with self.subTest(op=op):
                new,old=self.compare('A:#A\nA:#B\nC:C=A'+op+'B\nT:#C\nE:',
                                     (f'{a:02}',f'{b:02}'),keys=f'{a:02}{b:02}')
                if op=='/':
                    self.assertEqual(new.remainder,(old.mem[0x19]>>4)*10+(old.mem[0x19]&15))

    def test_literal(self):
        self.compare('C:A=\x1b\x09+\x1b\x04\nT:#A\nE:')

    def test_comparison(self):
        for op,a,b in [('=',4,4),('=',3,4),('<',3,4),('>',4,3),('>',4,4)]:
            with self.subTest(op=op,a=a,b=b):
                self.compare('A:#A\nA:#B\nX:A'+op+'B\nY:T:YES\nN:T:NO\nE:',
                             (f'{a:02}',f'{b:02}'),keys=f'{a:02}{b:02}')

    def test_match_case(self):
        for answer in ('YES','yes','NO','YESTERDAY'):
            with self.subTest(answer=answer):
                self.compare('A:\nM:YES,Y\nY:T:OK\nN:T:NO\nE:',(answer,))

    def test_branch(self):
        self.compare('J:A\nT:SKIP\n%A:T:OK\nE:')

    def test_subroutine(self):
        self.compare('U:A\nT:BACK\nE:\n%A:T:SUB\nR:')

    def test_random_sequences(self):
        for seed in (1,12,165,255):
            with self.subTest(seed=seed):
                self.compare(('Q:09\nT:#Z\n'*5)+('Q:99\nT:#Z\n'*5)+'E:',seed=seed)
