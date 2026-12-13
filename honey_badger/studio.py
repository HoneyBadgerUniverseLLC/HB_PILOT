"""Honey Badger PILOT Studio — a small, local development environment."""
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from pathlib import Path
from debugger import Debugger
from pilot import PilotError
from recovery import Recovery
from version import VERSION

ROOT = Path(__file__).resolve().parent
DOCS = ROOT/'docs' if getattr(sys,'frozen',False) else ROOT.parent/'docs'


class Studio:
    def __init__(self, root, recovery=None, restore=True):
        self.root = root
        self.path = None
        self.saved = ''
        self.debug = None
        self.generation = 0
        self.breakpoints = set()
        self.recovery = recovery or Recovery()
        self.recovery_job = None
        self.tick_job = None
        root.title('Honey Badger PILOT '+VERSION)
        root.geometry('1100x760')
        root.minsize(760, 520)
        root.option_add('*Font', 'Helvetica 14')
        self.mode = tk.StringVar(value='modern')
        self.status = tk.StringVar(value='Ready')
        self.input_value = tk.StringVar()
        self.buttons = {}
        toolbar = ttk.Frame(root, padding=8)
        toolbar.pack(fill='x')
        for label, action in [('New',self.new),('Open',self.open),('Save',self.save),
                              ('Run',self.run),('Continue',self.resume),('Pause',self.pause),
                              ('Step',self.step),('Stop',self.stop)]:
            b = ttk.Button(toolbar,text=label,command=action)
            b.pack(side='left',padx=2)
            self.buttons[label] = b
        modes = ttk.Combobox(toolbar,textvariable=self.mode,values=('modern','1981','v42'),
                             state='readonly',width=9)
        modes.pack(side='right')
        modes.bind('<<ComboboxSelected>>',self.mode_changed)
        self.make_menu()

        vertical = ttk.Panedwindow(root,orient='vertical')
        vertical.pack(fill='both',expand=True,padx=10,pady=4)
        upper = ttk.Panedwindow(vertical,orient='horizontal')
        terminal = ttk.Frame(vertical)
        vertical.add(upper,weight=3)
        vertical.add(terminal,weight=2)
        source = ttk.Frame(upper)
        inspector = ttk.Frame(upper,padding=(8,0))
        upper.add(source,weight=4)
        upper.add(inspector,weight=1)
        ttk.Label(source,text='Source  ·  click line numbers for breakpoints').pack(anchor='w')
        body = ttk.Frame(source)
        body.pack(fill='both',expand=True)
        self.gutter = tk.Canvas(body,width=56,highlightthickness=0,background='#e9eae5')
        self.gutter.pack(side='left',fill='y')
        self.gutter.bind('<Button-1>',self.click_gutter)
        self.editor = tk.Text(body,font='TkFixedFont',undo=True,wrap='none',
                              background='#f8f7f2',foreground='#202020',insertbackground='#202020')
        self.editor.configure(font=('Menlo',16) if sys.platform=='darwin' else ('Courier',14))
        scroll = ttk.Scrollbar(body,command=self.editor.yview)
        scroll.pack(side='right',fill='y')
        self.editor.pack(side='left',fill='both',expand=True)
        horizontal = ttk.Scrollbar(source,orient='horizontal',command=self.editor.xview)
        horizontal.pack(fill='x')
        self.editor.configure(xscrollcommand=horizontal.set)
        self.editor.configure(yscrollcommand=lambda a,b:(scroll.set(a,b),self.redraw_gutter()))
        self.editor.tag_configure('keyword',foreground='#215a92')
        self.editor.tag_configure('current',background='#f6e7b9')
        self.editor.bind('<<Modified>>',self.on_modified)
        self.editor.bind('<Configure>',lambda e:self.redraw_gutter())

        ttk.Label(inspector,text='Variables').pack(anchor='w')
        self.variables = ttk.Treeview(inspector,columns=('value',),show='tree headings',height=8)
        self.variables.heading('#0',text='Name')
        self.variables.heading('value',text='Value')
        self.variables.column('#0',width=80,stretch=False)
        self.variables.column('value',width=110)
        self.variables.pack(fill='both',expand=True)
        ttk.Label(inspector,text='Return stack').pack(anchor='w',pady=(8,0))
        self.stack = tk.Listbox(inspector,height=4)
        self.stack.pack(fill='both',expand=True)

        ttk.Label(terminal,text='Terminal').pack(anchor='w')
        output_frame = ttk.Frame(terminal)
        output_frame.pack(fill='both',expand=True)
        self.output = tk.Text(output_frame,font=('Menlo',15) if sys.platform=='darwin' else ('Courier',13),
                              background='#17201b',foreground='#c7edc4',state='disabled',wrap='word')
        out_scroll = ttk.Scrollbar(output_frame,command=self.output.yview)
        out_scroll.pack(side='right',fill='y')
        self.output.configure(yscrollcommand=out_scroll.set)
        self.output.pack(fill='both',expand=True)
        entrybar = ttk.Frame(terminal)
        entrybar.pack(fill='x',pady=4)
        self.prompt = ttk.Label(entrybar,text='Input')
        self.prompt.pack(side='left',padx=(0,8))
        self.entry = ttk.Entry(entrybar,textvariable=self.input_value,state='disabled')
        self.entry.pack(side='left',fill='x',expand=True)
        self.entry.bind('<Return>',lambda e:self.submit())
        self.send = ttk.Button(entrybar,text='Send',command=self.submit,state='disabled')
        self.send.pack(side='right',padx=(8,0))
        ttk.Label(root,textvariable=self.status,padding=8).pack(fill='x')
        self.set_source((ROOT/'examples'/'welcome.pilot').read_text())
        if restore:
            if self.recovery_job:
                root.after_cancel(self.recovery_job)
                self.recovery_job = None
            self.restore_snapshot()
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.bind('<Destroy>',self.on_destroy,add='+')
        for key,action in [('s',self.save),('o',self.open),('f',self.find),('n',self.new)]:
            modifier = 'Command' if sys.platform=='darwin' else 'Control'
            root.bind(f'<{modifier}-{key}>',lambda e,a=action:(a(),'break')[1])
        for key,action in [('F5',self.run),('F8',self.resume),('F9',self.toggle_current),('F10',self.step)]:
            root.bind(f'<{key}>',lambda e,a=action:(a(),'break')[1])

    def make_menu(self):
        menu = tk.Menu(self.root)
        file = tk.Menu(menu,tearoff=False)
        for text,action in [('New',self.new),('Open',self.open),('Save',self.save),
                            ('Save As',lambda:self.save(True)),('Exit',self.close)]:
            file.add_command(label=text,command=action)
        menu.add_cascade(label='File',menu=file)
        edit = tk.Menu(menu,tearoff=False)
        edit.add_command(label='Find',command=self.find)
        edit.add_command(label='Replace All',command=self.replace)
        menu.add_cascade(label='Edit',menu=edit)
        debug = tk.Menu(menu,tearoff=False)
        for text,action in [('Run',self.run),('Continue',self.resume),('Pause',self.pause),
                            ('Step',self.step),('Stop',self.stop),('Toggle Breakpoint',self.toggle_current)]:
            debug.add_command(label=text,command=action)
        menu.add_cascade(label='Debug',menu=debug)
        examples = tk.Menu(menu,tearoff=False)
        for path in sorted((ROOT/'examples').glob('*.pilot')):
            examples.add_command(label=path.stem,command=lambda p=path:self.open_example(p))
        menu.add_cascade(label='Examples',menu=examples)
        helpmenu = tk.Menu(menu,tearoff=False)
        helpmenu.add_command(label='Language Reference',command=self.reference)
        menu.add_cascade(label='Help',menu=helpmenu)
        self.root.config(menu=menu)

    def source(self):
        return self.editor.get('1.0','end-1c')

    def redraw_gutter(self):
        if not hasattr(self,'editor'):
            return
        self.gutter.delete('all')
        i = self.editor.index('@0,0')
        while True:
            info = self.editor.dlineinfo(i)
            if info is None:
                break
            line = int(i.split('.')[0])
            y = info[1] + info[3]/2
            self.gutter.create_text(48,y,text=str(line),anchor='e',fill='#536158')
            if line in self.breakpoints:
                self.gutter.create_oval(5,y-5,15,y+5,fill='#ad3c36',outline='')
            nxt = self.editor.index(f'{i}+1line linestart')
            if nxt == i or self.editor.compare(nxt,'>=','end'):
                break
            i = nxt

    def click_gutter(self,event):
        self.toggle_breakpoint(int(self.editor.index(f'@0,{event.y}').split('.')[0]))

    def toggle_current(self):
        self.toggle_breakpoint(int(self.editor.index('insert').split('.')[0]))

    def toggle_breakpoint(self,line):
        if line in self.breakpoints:
            self.breakpoints.remove(line)
        else:
            self.breakpoints.add(line)
        if self.debug:
            self.debug.breakpoints = set(self.breakpoints)
        self.redraw_gutter()

    def on_modified(self,event=None):
        if not self.editor.edit_modified():
            return
        self.editor.edit_modified(False)
        self.editor.tag_remove('keyword','1.0','end')
        for i,line in enumerate(self.source().split('\n'),1):
            if ':' in line:
                self.editor.tag_add('keyword',f'{i}.0',f'{i}.{line.index(":")+1}')
        if self.debug and self.debug.source != self.source():
            self.stop()
        self.redraw_gutter()
        self.schedule_recovery()

    def schedule_recovery(self):
        if self.recovery_job:
            self.root.after_cancel(self.recovery_job)
        self.recovery_job = self.root.after(400,self.write_recovery)

    def cancel_recovery(self):
        if self.recovery_job is not None:
            self.root.after_cancel(self.recovery_job)
            self.recovery_job = None

    def on_destroy(self,event):
        if event.widget is self.root:
            self.cancel_recovery()
            self.cancel_tick()

    def write_recovery(self):
        self.cancel_recovery()
        try:
            if self.dirty():
                self.recovery.store(self.source(),self.mode.get(),self.path)
            else:
                self.recovery.clear()
        except (OSError,ValueError) as e:
            self.status.set('Recovery warning: '+str(e))

    def restore_snapshot(self):
        try:
            snap = self.recovery.load()
        except (OSError,ValueError) as e:
            self.status.set('Recovery warning: '+str(e))
            return
        if snap and messagebox.askyesno('Recover source','Restore unsaved source from the previous session?'):
            self.mode.set(snap['mode'])
            self.set_source(snap['source'],recovered=True)
            self.status.set('Recovered unsaved copy — Save As to keep it')
        elif snap:
            try:
                self.recovery.clear()
            except OSError as e:
                self.status.set('Recovery warning: '+str(e))

    def dirty(self):
        return self.source()!=self.saved

    def confirm(self):
        return not self.dirty() or messagebox.askyesno('Unsaved source','Discard unsaved changes?')

    def set_source(self,source,path=None,recovered=False):
        self.stop()
        self.breakpoints.clear()
        self.path = path
        self.editor.delete('1.0','end')
        self.editor.insert('1.0',source)
        self.editor.edit_reset()
        self.saved = None if recovered else source
        self.redraw_gutter()
        self.status.set('Ready')
        self.schedule_recovery()

    def new(self):
        if self.confirm():
            self.set_source('')

    def open(self):
        if not self.confirm():
            return
        path = filedialog.askopenfilename(filetypes=[('PILOT source','*.pilot'),('All files','*')])
        if path:
            try:
                self.set_source(Path(path).read_text(encoding='utf-8'),Path(path))
            except (OSError,UnicodeError) as e:
                messagebox.showerror('Open',str(e))

    def open_example(self,path):
        if self.confirm():
            self.mode.set('v42' if path.stem.startswith('v42_') else '1981' if path.stem=='1981' else 'modern')
            self.set_source(path.read_text(encoding='utf-8'))

    def save(self,save_as=False):
        path = self.path
        if path is None or save_as:
            selected = filedialog.asksaveasfilename(defaultextension='.pilot',filetypes=[('PILOT source','*.pilot')])
            if not selected:
                return
            path = Path(selected)
        try:
            source = self.source()
            path.write_text(source,encoding='utf-8')
            self.path,self.saved = path,source
            self.write_recovery()
            self.status.set('Saved '+path.name)
        except OSError as e:
            messagebox.showerror('Save',str(e))

    def close(self):
        if self.confirm():
            self.cancel_recovery()
            try:
                self.recovery.clear()
            except OSError as e:
                messagebox.showerror('Recovery',str(e))
                return
            self.root.destroy()

    def find(self):
        query = simpledialog.askstring('Find','Find text:',parent=self.root)
        if query:
            hit = self.editor.search(query,'insert+1c',stopindex='end') or self.editor.search(query,'1.0',stopindex='end')
            if hit:
                self.editor.tag_remove('sel','1.0','end')
                self.editor.tag_add('sel',hit,f'{hit}+{len(query)}c')
                self.editor.mark_set('insert',hit)
                self.editor.see(hit)
            else:
                self.status.set('Not found')

    def replace(self):
        old = simpledialog.askstring('Replace All','Find:',parent=self.root)
        if not old:
            return
        new = simpledialog.askstring('Replace All','Replace with:',parent=self.root)
        if new is None:
            return
        source = self.source()
        count = source.count(old)
        self.editor.edit_separator()
        self.editor.delete('1.0','end')
        self.editor.insert('1.0',source.replace(old,new))
        self.editor.edit_separator()
        self.status.set(f'Replaced {count} occurrence(s)')

    def reference(self):
        window = tk.Toplevel(self.root)
        window.title('PILOT Language Reference')
        text = tk.Text(window,wrap='word',padx=12,pady=12,width=80,height=30)
        text.pack(fill='both',expand=True)
        text.insert('1.0',(DOCS/'LANGUAGE.md').read_text(encoding='utf-8'))
        text.configure(state='disabled')

    def emit(self,text):
        self.output.configure(state='normal')
        self.output.insert('end',str(text)+'\n')
        self.output.see('end')
        self.output.configure(state='disabled')

    def clear_output(self):
        self.output.configure(state='normal')
        self.output.delete('1.0','end')
        self.output.configure(state='disabled')

    def mode_changed(self,event=None):
        self.stop()
        self.schedule_recovery()

    def prepare(self):
        self.clear_output()
        try:
            self.debug = Debugger(self.source(),self.emit,self.mode.get(),self.breakpoints)
            return True
        except PilotError as e:
            self.emit(str(e))
            self.status.set('Cannot run source')
            return False

    def cancel_tick(self):
        if self.tick_job is not None:
            self.root.after_cancel(self.tick_job)
            self.tick_job = None

    def stop(self):
        self.cancel_tick()
        self.generation += 1
        self.debug = None
        self.input_value.set('')
        self.refresh()
        self.status.set('Stopped')

    def run(self):
        self.stop()
        if self.prepare():
            self.debug.start()
            self.tick(self.generation)

    def resume(self):
        if self.debug and self.debug.state=='paused':
            self.debug.resume()
            self.tick(self.generation)

    def pause(self):
        if self.debug and self.debug.state=='running':
            self.debug.pause()
            self.cancel_tick()
            self.generation += 1
            self.refresh()

    def step(self):
        if not self.debug or self.debug.state in ('finished','error'):
            if not self.prepare():
                return
        self.debug.step()
        self.refresh()

    def submit(self):
        if not self.debug or self.debug.state!='waiting':
            return
        value = self.input_value.get()
        self.input_value.set('')
        self.emit('> '+value)
        self.debug.submit(value)
        self.debug.finish_input_step()
        if self.debug.state=='running':
            self.tick(self.generation)
        else:
            self.refresh()

    def tick(self,generation):
        self.tick_job = None
        if generation!=self.generation or not self.debug or self.debug.state!='running':
            return
        self.debug.tick()
        self.refresh()
        if self.debug.state=='running':
            self.tick_job = self.root.after(5,lambda:self.tick(generation))

    def refresh(self):
        d = self.debug
        state = d.state if d else 'idle'
        waiting = state=='waiting'
        for widget in (self.entry,self.send):
            widget.configure(state='normal' if waiting else 'disabled')
        self.prompt.configure(text=d.prompt if waiting else 'Input')
        self.buttons['Continue'].configure(state='normal' if state=='paused' else 'disabled')
        self.buttons['Pause'].configure(state='normal' if state=='running' else 'disabled')
        self.buttons['Step'].configure(state='disabled' if state in ('running','waiting') else 'normal')
        self.buttons['Stop'].configure(state='normal' if d else 'disabled')
        self.editor.tag_remove('current','1.0','end')
        for item in self.variables.get_children():
            self.variables.delete(item)
        self.stack.delete(0,'end')
        if d:
            values,stack = d.snapshot()
            for key,value in sorted(values.items()):
                self.variables.insert('','end',text=key,values=(value,))
            for line in stack:
                self.stack.insert('end',f'Return to {line}')
            if d.line is not None:
                self.editor.tag_add('current',f'{d.line}.0',f'{d.line}.end')
                self.editor.see(f'{d.line}.0')
            self.status.set(f'{state.capitalize()} · {d.machine.steps} steps'+(f' · Line {d.line}' if d.line else ''))
            if state=='error':
                self.emit('Error: '+d.error)
            if waiting:
                self.entry.focus_set()


def smoke_test():
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        root = tk.Tk()
        root.withdraw()
        app = Studio(root, Recovery(Path(folder)/'recovery.json'), restore=False)
        try:
            assert (DOCS/'LANGUAGE.md').is_file()
            assert len(list((ROOT/'examples').glob('*.pilot'))) == 10
            app.set_source('T:SHIP READY\nE:')
            root.update()
            app.run()
            assert app.debug.state == 'finished'
            assert 'SHIP READY' in app.output.get('1.0','end')
            app.set_source('A:$A\nT:$A\nE:')
            app.mode.set('v42')
            root.update()
            app.run()
            assert app.debug.state == 'waiting'
            app.input_value.set('FREDDIE')
            app.submit()
            assert app.debug.state == 'finished'
            assert 'FREDDIE' in app.output.get('1.0','end')
        finally:
            root.destroy()
    return 0


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--self-test':
        sys.exit(smoke_test())
    if len(sys.argv)>1 and sys.argv[1]=='--run':
        from cli import main
        sys.exit(main())
    root=tk.Tk()
    app=Studio(root)
    if len(sys.argv)>1:
        p=Path(sys.argv[1])
        app.set_source(p.read_text(encoding='utf-8'),p)
    root.mainloop()
