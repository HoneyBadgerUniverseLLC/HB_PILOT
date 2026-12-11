"""Honey Badger PILOT: a small, independent Python interpreter."""
import re
from dataclasses import dataclass

class PilotError(Exception):
    pass

@dataclass(frozen=True)
class Instruction:
    line: int
    op: str
    arg: str

def compile_source(source):
    code=[]; labels={}
    for n, raw in enumerate(source.splitlines(),1):
        s=raw.strip()
        if not s or s.startswith(';'): continue
        if s.startswith('%'):
            label, sep, rest=s[1:].partition(':')
            label=label.strip().upper()
            if not re.fullmatch(r'[A-Z0-9_]+',label) or label in labels:
                raise PilotError(f'Line {n}: invalid or duplicate label')
            labels[label]=len(code)
            if not sep or not rest.strip(): continue
            s=rest.strip()
        op, sep, arg=s.partition(':')
        op=op.upper().strip()
        if not sep or op not in {'T','A','M','Y','N','J','U','R','E','B','Z','C','X','REM','Q'}:
            raise PilotError(f'Line {n}: unknown statement {op}')
        code.append(Instruction(n,op,arg))
    return code,labels

class Machine:
    def __init__(self,source,write=print,read=input,legacy=False):
        self.code,self.labels=compile_source(source)
        self.write=write; self.read=read; self.legacy=legacy
        self.pc=0; self.done=False; self.matched=False
        self.answer=''; self.variables={}; self.stack=[]; self.steps=0
    def expand(self,s):
        if self.legacy: return s
        return re.sub(r'\$\{([A-Za-z_][A-Za-z0-9_]*)\}',lambda m:str(self.variables.get(m[1].upper(),'')),s)
    def jump(self,label):
        label=label.strip().upper().lstrip('%')
        if label not in self.labels: raise PilotError(f'Unknown label {label}')
        self.pc=self.labels[label]
    def value(self,s):
        s=s.strip().upper()
        if re.fullmatch(r'[+-]?\d+',s): return int(s)
        if re.fullmatch(r'[A-Z_][A-Z0-9_]*',s):
            v=self.variables.get(s,0)
            try: return int(v)
            except (ValueError,TypeError): raise PilotError(f'{s} is not numeric')
        raise PilotError(f'Invalid numeric operand {s!r}')
    def name(self,s):
        s=s.strip().upper().lstrip('#$')
        if not re.fullmatch(r'[A-Z_][A-Z0-9_]*',s): raise PilotError('Invalid variable name')
        return s
    def execute(self,op,arg):
        if self.legacy and op not in {'T','A','E','J','B','Z'}:
            raise PilotError(f'{op}: not yet qualified in historical subset')
        if op=='T':
            if self.legacy and any(c in arg for c in '#$'): raise PilotError('Historical variable substitution not qualified')
            self.write(self.expand(arg))
        elif op=='A':
            if self.legacy and arg: raise PilotError('Historical subset accepts A: only')
            name=self.name(arg) if arg.strip() else 'ANSWER'
            self.answer=self.read('Input: ')
            if self.answer is None: raise PilotError('Input cancelled')
            self.variables[name]=self.answer; self.variables['ANSWER']=self.answer
            if self.legacy: self.write('')
        elif op=='M':
            self.matched=any(self.answer.casefold().startswith(x.strip().casefold()) for x in arg.split(',') if x.strip())
        elif op in ('Y','N'):
            if self.matched==(op=='Y'):
                inner,sep,rest=arg.partition(':')
                if not sep: raise PilotError('Conditional requires a statement, e.g. Y:T:Yes')
                self.execute(inner.strip().upper(),rest)
        elif op in ('B','Z'):
            name=self.name(arg)
            self.variables[name]=0 if op=='Z' else (self.value(name)+1)%(100 if self.legacy else 10**100) if self.legacy else self.value(name)+1
            if self.legacy: self.write('')
        elif op in ('J','U'):
            if op=='U':
                if len(self.stack)>=1000: raise PilotError('Subroutine stack limit')
                self.stack.append(self.pc)
            self.jump(arg)
            if self.legacy: self.write('')
        elif op=='R':
            if not self.stack: raise PilotError('Return without subroutine')
            self.pc=self.stack.pop()
        elif op=='C':
            name,sep,expr=arg.partition('=')
            if not sep: raise PilotError('Use C:NAME=VALUE or C:NAME=A+2')
            m=re.fullmatch(r'\s*([+-]?\d+|[A-Za-z_][A-Za-z0-9_]*)\s*(?:([+*\-/])\s*([+-]?\d+|[A-Za-z_][A-Za-z0-9_]*))?\s*',expr)
            if not m: raise PilotError('Invalid arithmetic expression')
            a=self.value(m[1])
            if m[2]:
                b=self.value(m[3])
                if m[2]=='/' and b==0: raise PilotError('Division by zero')
                a={'+':lambda:a+b,'-':lambda:a-b,'*':lambda:a*b,'/':lambda:a//b}[m[2]]()
            self.variables[self.name(name)]=a
        elif op=='X':
            m=re.fullmatch(r'\s*([^<>=!]+?)\s*(<=|>=|!=|=|<|>)\s*([^<>=!]+)\s*',arg)
            if not m: raise PilotError('Use X:VALUE=VALUE')
            a,b=self.value(m[1]),self.value(m[3])
            self.matched={'=':a==b,'!=':a!=b,'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b}[m[2]]
        elif op=='E': self.done=True
        elif op=='REM': pass
        elif op=='Q': raise PilotError('Q is reserved for a future historical reconstruction')
        else: raise PilotError(f'Unknown statement {op}')
    def step(self):
        if self.done or self.pc>=len(self.code): self.done=True; return
        if self.steps>=100000: raise PilotError('Execution limit reached')
        ins=self.code[self.pc]; self.pc+=1; self.steps+=1
        try: self.execute(ins.op,ins.arg)
        except PilotError as e: raise PilotError(f'Line {ins.line}: {e}') from e
        if self.pc>=len(self.code): self.done=True
    def run(self):
        while not self.done: self.step()
