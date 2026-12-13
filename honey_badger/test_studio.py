"""GUI integration tests; skipped when Tk or a display is unavailable."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

class StudioTests(unittest.TestCase):
    def setUp(self):
        try:
            import tkinter as tk
        except ImportError:
            self.skipTest('Tk unavailable')
        try:
            root=tk.Tk()
        except tk.TclError:
            self.skipTest('Display unavailable')
        self.addCleanup(root.destroy)
        root.withdraw()
        from studio import Studio
        from recovery import Recovery
        folder=TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=root
        self.app=Studio(root,Recovery(Path(folder.name)/'recovery.json'),restore=False)

    def test_breakpoint_and_terminal(self):
        a=self.app
        a.set_source('T:ONE\nA:NAME\nT:'+chr(36)+'{NAME}\nE:')
        self.root.update()
        a.toggle_breakpoint(2)
        a.run()
        self.assertEqual(a.debug.state,'paused')
        a.resume()
        self.assertEqual(a.debug.state,'waiting')
        a.input_value.set('James')
        a.submit()
        self.assertEqual(a.debug.state,'finished')
        self.assertIn('James',a.output.get('1.0','end'))


        # Reuse the same Tk root (macOS Aqua cannot reliably recreate it).
        a.set_source('A:$A\nT:$A\nE:')
        a.mode.set('v42')
        self.root.update()
        a.step()
        self.assertEqual(a.debug.state,'waiting')
        a.input_value.set('FREDDIE')
        a.submit()
        self.assertEqual(a.debug.state,'paused')
        a.step();a.step()
        self.assertEqual(a.debug.state,'finished')
        a.editor.insert('end','\nT:UNSAVED')
        self.root.update()
        a.write_recovery()
        self.assertIn('UNSAVED',a.recovery.load()['source'])
