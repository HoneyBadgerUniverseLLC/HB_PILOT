import unittest
from debugger import Debugger
from recovery import Recovery
from pathlib import Path
from tempfile import TemporaryDirectory

class DebuggerTests(unittest.TestCase):
    def test_breakpoint_and_continue(self):
        out=[]
        d=Debugger('T:ONE\nT:TWO\nE:',out.append,breakpoints={2})
        d.start();d.tick()
        self.assertEqual((d.state,d.line,out),('paused',2,['ONE']))
        d.resume();d.tick()
        self.assertEqual((d.state,out),('finished',['ONE','TWO']))

    def test_first_line_breakpoint(self):
        d=Debugger('E:',lambda _:None,breakpoints={1})
        d.start();d.tick()
        self.assertEqual(d.state,'paused')

    def test_loop_breakpoint(self):
        d=Debugger('%A:J:A',lambda _:None,breakpoints={1})
        d.start();d.tick();d.resume();d.tick()
        self.assertEqual((d.state,d.machine.steps),('paused',1))

    def test_nonblocking_input(self):
        out=[]
        d=Debugger('A:NAME\nT:'+chr(36)+'{NAME}\nE:',out.append)
        d.start();d.tick()
        self.assertEqual((d.state,d.machine.steps,d.line),('waiting',0,1))
        d.submit('James');d.tick()
        self.assertEqual((d.state,out,d.machine.steps),('finished',['James'],3))

    def test_single_step_input(self):
        d=Debugger('A:$A\nT:$A\nE:',lambda _:None,mode='v42')
        d.step()
        self.assertEqual(d.state,'waiting')
        d.submit('FREDDIE');d.finish_input_step()
        self.assertEqual((d.state,d.line,d.snapshot()[0]['$A']),('paused',2,'FREDDIE'))

    def test_call_stack(self):
        d=Debugger('U:A\nE:\n%A:T:SUB\nR:',lambda _:None)
        d.step()
        self.assertEqual(d.snapshot()[1],[2])

    def test_error(self):
        d=Debugger('C:A=1/0',lambda _:None)
        d.start();d.tick()
        self.assertEqual(d.state,'error')
        self.assertIn('Line 1',d.error)

    def test_pause(self):
        d=Debugger('%A:J:A',lambda _:None)
        d.start();d.tick(3);d.pause();d.tick()
        self.assertEqual((d.state,d.machine.steps),('paused',3))

class RecoveryTests(unittest.TestCase):
    def test_roundtrip_and_clear(self):
        with TemporaryDirectory() as folder:
            r=Recovery(Path(folder)/'recovery.json')
            self.assertIsNone(r.load())
            r.store('T:HELLO','v42','old.pilot')
            self.assertEqual(r.load(),{'source':'T:HELLO','mode':'v42','path':'old.pilot'})
            r.store('E:','modern')
            self.assertEqual(r.load()['source'],'E:')
            r.clear()
            self.assertIsNone(r.load())
