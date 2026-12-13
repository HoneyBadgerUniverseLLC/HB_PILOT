import unittest
from pathlib import Path
from freddie import create_machine
from version import VERSION

class ExamplesTests(unittest.TestCase):
    def test_all_examples(self):
        cases={
            '1981':('1981',[], 'FREDDIE PILOT LIVES AGAIN!'),
            'welcome':('modern',['James','yes'],'Welcome back!'),
            'geography':('modern',['Des Moines'],'Correct!'),
            'adventure':('modern',['north'],'You discover a cabin.'),
            'vocabulary':('modern',['hola','gracias'],'Correct!'),
            'subroutines':('modern',[],'Double five is 10.'),
            'v42_strings':('v42',['FREDDIE'],'HELLO FREDDIE!'),
            'v42_quiz':('v42',['42'],'CORRECT!'),
            'math_quiz':('modern',['0'],''),
            'guess':('modern',[str(i) for i in range(1,11)],'Correct!'),
        }
        folder=Path(__file__).parent/'examples'
        self.assertEqual({p.stem for p in folder.glob('*.pilot')},set(cases))
        for name,(mode,answers,expected) in cases.items():
            with self.subTest(name=name):
                out=[]; replies=iter(answers)
                m=create_machine((folder/(name+'.pilot')).read_text(),out.append,lambda _:next(replies),mode=mode)
                m.run()
                self.assertTrue(m.done)
                if expected: self.assertIn(expected,out)

    def test_release_version(self):
        self.assertEqual(VERSION,(Path(__file__).parents[1]/'VERSION').read_text().strip())
