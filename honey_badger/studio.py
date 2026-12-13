import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from pathlib import Path
from pilot import PilotError
from freddie import create_machine
import sys

ROOT=Path(__file__).resolve().parent
class Studio:
    def __init__(self,root):
        self.root=root; self.path=None; self.machine=None; self.running=False; self.generation=0
        root.title('Honey Badger PILOT 0.3'); root.geometry('1100x760'); root.minsize(720,500)
        root.option_add('*Font','Helvetica 14')
        bar=ttk.Frame(root,padding=8);bar.pack(fill='x')
        for title,action in [('New',self.new),('Open',self.open),('Save',self.save),('Run',self.run),('Step',self.step),('Stop',self.stop)]:
            ttk.Button(bar,text=title,command=action).pack(side='left',padx=3)
        self.mode=tk.StringVar(value='modern')
        modes=ttk.Combobox(bar,textvariable=self.mode,values=('modern','1981','v42'),state='readonly',width=10)
        modes.pack(side='right'); modes.bind('<<ComboboxSelected>>',lambda e:self.stop())
        panes=ttk.Panedwindow(root,orient='vertical');panes.pack(fill='both',expand=True,padx=10,pady=4)
        top=ttk.Frame(panes);bottom=ttk.Frame(panes);panes.add(top,weight=3);panes.add(bottom,weight=2)
        ttk.Label(top,text='PILOT source').pack(anchor='w')
        self.editor=tk.Text(top,font=('Menlo',16),undo=True,wrap='none',background='#f8f7f2',foreground='#202020',insertbackground='#202020')
        self.editor.pack(fill='both',expand=True)
        self.editor.tag_configure('keyword',foreground='#215a92');self.editor.tag_configure('current',background='#f6e7b9')
        self.editor.bind('<<Modified>>',self.highlight)
        ttk.Label(bottom,text='Terminal output').pack(anchor='w')
        self.output=tk.Text(bottom,font=('Menlo',15),background='#17201b',foreground='#c7edc4',state='disabled',wrap='word');self.output.pack(fill='both',expand=True)
        self.status=tk.StringVar(value='Ready');ttk.Label(root,textvariable=self.status,padding=8).pack(fill='x')
        self.editor.insert('1.0',(ROOT/'examples'/'welcome.pilot').read_text())
        root.bind('<Command-s>',lambda e:self.save()); root.bind('<Command-o>',lambda e:self.open())
        root.bind('<Command-r>',lambda e:self.run())
        root.protocol('WM_DELETE_WINDOW',self.close)
    def highlight(self,event=None):
        if not self.editor.edit_modified(): return
        self.editor.edit_modified(False);self.editor.tag_remove('keyword','1.0','end')
        for i,line in enumerate(self.editor.get('1.0','end-1c').splitlines(),1):
            if ':' in line: self.editor.tag_add('keyword',f'{i}.0',f'{i}.{line.index(":")+1}')
    def confirm(self):
        return not self.dirty() or messagebox.askyesno('Unsaved source','Discard unsaved changes?')
    def dirty(self):
        return self.editor.get('1.0','end-1c')!=getattr(self,'saved','')
    def set_source(self,s,path=None):
        self.stop(); self.path=path;self.editor.delete('1.0','end');self.editor.insert('1.0',s);self.saved=s
    def new(self):
        if self.confirm(): self.set_source('')
    def open(self):
        if not self.confirm(): return
        path=filedialog.askopenfilename(filetypes=[('PILOT source','*.pilot'),('All files','*')])
        if path:
            try:self.set_source(Path(path).read_text(),Path(path))
            except (OSError,UnicodeError) as e:messagebox.showerror('Open',str(e))
    def save(self):
        if self.path is None:
            path=filedialog.asksaveasfilename(defaultextension='.pilot',filetypes=[('PILOT source','*.pilot')])
            if not path:return
            self.path=Path(path)
        try:
            s=self.editor.get('1.0','end-1c');self.path.write_text(s);self.saved=s;self.status.set('Saved '+self.path.name)
        except OSError as e:messagebox.showerror('Save',str(e))
    def close(self):
        if self.confirm(): self.root.destroy()
    def emit(self,text):
        self.output.configure(state='normal'); self.output.insert('end',str(text)+'\n');self.output.see('end');self.output.configure(state='disabled')
    def prepare(self):
        self.output.configure(state='normal');self.output.delete('1.0','end');self.output.configure(state='disabled')
        self.machine=create_machine(self.editor.get('1.0','end-1c'),self.emit,lambda p:simpledialog.askstring('PILOT input',p,parent=self.root),mode=self.mode.get())
    def stop(self):
        self.generation+=1;self.running=False;self.machine=None;self.status.set('Stopped');self.editor.tag_remove('current','1.0','end')
    def run(self):
        self.stop()
        try:self.prepare()
        except PilotError as e:self.emit(e);return
        self.running=True;self.tick(self.generation)
    def tick(self,g):
        if not self.running or g!=self.generation:return
        for _ in range(40):
            if not self.advance():return
        self.root.after(1,lambda:self.tick(g))
    def advance(self):
        m=self.machine
        try:
            if not m.done and m.pc<len(m.code):
                n=m.code[m.pc].line; self.editor.tag_remove('current','1.0','end');self.editor.tag_add('current',f'{n}.0',f'{n}.end');self.editor.see(f'{n}.0')
            m.step()
            self.status.set(f'{m.steps} steps | '+ '  '.join(f'{k}={v}' for k,v in sorted(m.variables.items()))[:120])
            if m.done:self.running=False;self.status.set(f'Finished ({m.steps} steps)');return False
            return True
        except (PilotError,RecursionError) as e:self.emit('Error: '+str(e));self.running=False;self.machine=None;return False
    def step(self):
        if self.running:return
        if not self.machine or self.machine.done:
            try:self.prepare()
            except PilotError as e:self.emit(e);return
        self.advance()

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--run':
        from cli import main
        sys.exit(main())
    else:
        root=tk.Tk();app=Studio(root)
        if len(sys.argv)>1:
            p=Path(sys.argv[1]);app.set_source(p.read_text(),p)
        else:app.saved=app.editor.get('1.0','end-1c')
        root.mainloop()
