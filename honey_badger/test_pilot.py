import unittest
from pilot import Machine,PilotError
class PilotTests(unittest.TestCase):
    def execute(self,src,answer='YES',legacy=False):
        out=[];m=Machine(src,out.append,lambda _:answer,legacy);m.run();return out,m
    def test_text(self):
        self.assertEqual(self.execute('T:HELLO\nE:')[0],['HELLO'])
    def test_match(self):
        self.assertEqual(self.execute('A:\nM:YES,Y\nY:T:OK\nN:T:NO\nE:')[0],['OK'])
        self.assertEqual(self.execute('A:\nM:YES,Y\nY:T:OK\nN:T:NO\nE:','NO')[0],['NO'])
    def test_variables(self):
        out,m=self.execute('Z:A\nB:A\nC:A=A+4\nX:A=5\nY:T:${A}\nE:')
        self.assertEqual(out,['5'])
    def test_jump(self):
        self.assertEqual(self.execute('J:A\nT:SKIP\n%A:T:OK\nE:')[0],['OK'])
    def test_subroutine(self):
        self.assertEqual(self.execute('U:SUB\nT:END\nE:\n%SUB:T:SUB\nR:')[0],['SUB','END'])
    def test_error(self):
        with self.assertRaises(PilotError):self.execute('C:A=1/0')
    def test_legacy(self):
        self.assertEqual(self.execute('A:\nT:THANKS\nE:',legacy=True)[0],['','THANKS'])
        self.assertEqual(self.execute('J:A\nT:SKIP\n%A:T:OK\nE:',legacy=True)[0],['','OK'])
        with self.assertRaises(PilotError):self.execute('M:YES,',legacy=True)
if __name__=='__main__':unittest.main()
