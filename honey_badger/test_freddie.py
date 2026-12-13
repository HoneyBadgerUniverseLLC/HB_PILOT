import unittest
from freddie import FreddieMachine, create_machine
from pilot import PilotError

class FreddieTests(unittest.TestCase):
    def test_modes(self):
        self.assertIsInstance(create_machine('E:',mode='v42'), FreddieMachine)
        self.assertTrue(create_machine('E:',mode='1981').legacy)
        self.assertFalse(create_machine('E:').legacy)
        with self.assertRaises(PilotError):
            create_machine('E:',mode='other')

    def test_bad_syntax(self):
        for source in ('T:#','A:#1','Q:00','C:A=2+3','Y:S:A=X','R:','J:Z'):
            with self.subTest(source=source), self.assertRaises(PilotError):
                FreddieMachine(source,write=lambda _:None).run()

    def test_raw_bcd(self):
        machine=FreddieMachine('C:A=\x1b\x09+\x1b\x04')
        machine.run()
        self.assertEqual(machine.variables['A'],13)

    def test_distinct_string_and_numeric(self):
        answers=iter(['HELLO','12'])
        out=[]
        FreddieMachine('A:$A\nA:#A\nT:$A/#A',out.append,lambda _:next(answers)).run()
        self.assertEqual(out,['HELLO/12'])

    def test_seed_range(self):
        with self.assertRaises(PilotError):
            FreddieMachine('E:',seed=0)

    def test_limit(self):
        with self.assertRaisesRegex(PilotError,'Execution limit'):
            FreddieMachine('%A:J:A',max_steps=3).run()
