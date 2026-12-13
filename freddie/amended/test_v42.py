import unittest
from unittest.mock import patch
import test_reviewed
import test_v41
from v42 import Terminal, NUMERIC, STRINGS

class ReviewedRegression(test_reviewed.ReviewTests):
    def setUp(self):
        p = patch.object(test_reviewed, 'Terminal', Terminal)
        p.start()
        self.addCleanup(p.stop)

class DivisionRegression(test_v41.ArithmeticTests):
    def setUp(self):
        p = patch.object(test_v41, 'Terminal', Terminal)
        p.start()
        self.addCleanup(p.stop)

class V42Tests(unittest.TestCase):
    def execute(self, src, keys='', seed=165):
        t = Terminal(src, 0x500, keys, seed=seed)
        self.assertEqual(t.run(limit=200000), 'monitor')
        return t, [x for x in ''.join(t.out).replace('\x0c','').splitlines() if x]

    def test_strings(self):
        _, out = self.execute('A:$A\nA:$Z\nT:$A/$Z\nE:', 'HELLO\rWORLD\r')
        self.assertEqual(out, ['HELLO/WORLD'])

    def test_empty_and_uninitialized(self):
        _, out = self.execute('T:[$A]\nA:$A\nT:[$A]\nE:', '\r')
        self.assertEqual(out, ['[]','[]'])

    def test_string_limit_and_isolation(self):
        t, out = self.execute('A:$A\nA:$B\nT:$A/$B\nE:', '12345678901234567890\rOK\r')
        self.assertEqual(out, ['12345678901234/OK'])
        self.assertEqual(t.mem[STRINGS+14:STRINGS+16], [0,0])

    def test_string_backspace(self):
        _, out = self.execute('A:$A\nT:$A\nE:', '\x08AB\x08C\r')
        self.assertEqual(out, ['AC'])

    def test_invalid_string_variable(self):
        _, out = self.execute('A:$1\nE:')
        self.assertEqual(out, ['INVALID STRING VARIABLE'])

    def test_plain_answer_backspace(self):
        _, out = self.execute('A:\nM:AC\nY:T:OK\nN:T:NO\nE:', '\x08AB\x08C\r')
        self.assertEqual(out, ['OK'])

    def test_plain_answer_limit(self):
        t, _ = self.execute('A:\nE:', 'X'*80+'\r')
        self.assertEqual(t.mem[0xe8],48)
        self.assertEqual(t.mem[:48], [88]*48)

    def test_numeric_storage_isolation(self):
        t, out = self.execute('A:#z\nB:z\nT:#z\nU:A\nT:#z\nE:\n%A:R:', '09')
        self.assertEqual(out,['10','10'])
        self.assertEqual(t.mem[NUMERIC+ord('z')], 0x10)
        self.assertEqual(t.mem[0x08a0:0x08c0], Terminal().mem[0x08a0:0x08c0])

    def test_comparisons(self):
        for op, a, b, expected in [('=',4,4,'YES'),('=',3,4,'NO'),
                                    ('>',5,4,'YES'),('>',4,4,'NO'),
                                    ('<',3,4,'YES'),('<',4,4,'NO'),
                                    ('>',99,0,'YES'),('<',0,99,'YES')]:
            with self.subTest(op=op,a=a,b=b):
                _, out = self.execute('A:#A\nA:#B\nX:A'+op+'B\nY:T:YES\nN:T:NO\nE:', f'{a:02}{b:02}')
                self.assertEqual(out,[expected])

    def test_random_bounds(self):
        for bound in (1,2,9,10,99):
            with self.subTest(bound=bound):
                _, out = self.execute((f'Q:{bound:02}\nT:#Z\n')*20+'E:')
                values = list(map(int,out))
                self.assertTrue(all(0 <= n < bound for n in values))
                if bound>1:
                    self.assertGreater(len(set(values)),1)

    def test_random_repeatability(self):
        src = 'Q:99\nT:#Z\n'*10+'E:'
        self.assertEqual(self.execute(src,seed=12)[1],self.execute(src,seed=12)[1])
        self.assertNotEqual(self.execute(src,seed=12)[1],self.execute(src,seed=13)[1])

    def test_invalid_random_bounds(self):
        for arg in ('00','A1','1','123'):
            with self.subTest(arg=arg):
                self.assertEqual(self.execute('Q:'+arg+'\nE:')[1], ['INVALID Q BOUND'])

if __name__ == '__main__':
    unittest.main()
