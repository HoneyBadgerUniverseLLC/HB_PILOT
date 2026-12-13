"""Shared portable dialect cases; host C and compiled 65C02 console ABI model."""
import argparse
from collections import deque
from pathlib import Path
import subprocess
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"honey_badger"))
from freddie import FreddieMachine
from pilot import PilotError

CASES = [
    ('text', ['T:HELLO','E:'], [], ['HELLO']),
    ('math', ['C:A=99+2','T:#A','C:A=3-9','T:#A','C:A=12*12','T:#A',
              'C:A=25/4','T:#A','E:'], [], ['01','94','44','06']),
    ('counter', ['Z:A','B:A','B:A','T:#A','E:'], [], ['02']),
    ('compare', ['C:A=5','X:A>4','Y:T:YES','N:T:NO','E:'], [], ['YES']),
    ('match', ['A:','M:YES,Y','Y:T:OK','N:T:NO','E:'], ['YES'], ['OK']),
    ('match case', ['A:','M:YES,Y','Y:T:OK','N:T:NO','E:'], ['yes'], ['NO']),
    ('branch', ['J:A','T:SKIP','%A:T:OK','E:'], [], ['OK']),
    ('subroutine', ['U:A','T:BACK','E:','%A:T:SUB','R:'], [], ['SUB','BACK']),
    ('numeric input', ['A:#A','T:#A','E:'], ['24'], ['24']),
    ('zero divisor', ['C:A=1/0','E:'], [], ['DIVISION BY ZERO']),
    ('bad return', ['R:'], [], ['[PILOT ERROR]']),
    ('strings', ['A:$A','A:$Z','T:$A/$Z','E:'], ['HELLO','WORLD'], ['HELLO/WORLD']),
    ('string bounds', ['A:$A','T:$A','E:'], ['12345678901234567890'], ['12345678901234']),
    ('string numeric isolation', ['A:$A','A:#A','T:$A/#A','E:'], ['HELLO','24'], ['HELLO/24']),
    ('random', ['Q:99','T:#Z','Q:99','T:#Z','Q:01','T:#Z','E:'], [], ['64','75','00']),
    ('answer isolation', ['A:','A:#A','M:YES','Y:T:OK','N:T:NO','E:'], ['YES','24'], ['OK']),
    ('invalid random', ['Q:00','E:'], [], ['[PILOT ERROR]']),
]
def script(lines,answers,sep):
    return sep.join(lines+['/RUN']+answers+['/QUIT',''])
def check(out,expected,name,answers=(),gizmo=False):
    if gizmo:
        actual=out.split('/RUN\r\n',1)[1].split('PILOT> ',1)[0]
        for answer in answers:
            actual=actual.replace('? '+answer+'\r\n','',1)
    else:
        actual=out.rsplit('PILOT> ',2)[-2].replace('? ','')
    lines=[line for line in actual.splitlines() if line and line!='[END]']
    assert lines==expected,(name,expected,lines,out)

def reference(lines,answers,expected):
    # Native syntax uses decimal literals; V4.2 uses variables or raw BCD.
    # Translate literals into unused numeric slots initialized by input.
    used=set(re.findall(r'[A-Z]', '\n'.join(lines)))
    slots=iter(c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in used)
    constants={}
    def replace(m):
        value=int(m[0])
        if value not in constants:
            constants[value]=next(slots)
        return constants[value]
    converted=[]
    for line in lines:
        if line.startswith(('C:','X:')):
            line=re.sub(r'\d+',replace,line)
        converted.append(line)
    prefix=['A:#'+name for name in constants.values()]
    replies=iter([f'{v:02}' for v in constants]+list(answers))
    out=[]
    try:
        FreddieMachine('\n'.join(prefix+converted),out.append,lambda _:next(replies)).run()
    except PilotError as e:
        out.append('DIVISION BY ZERO' if 'DIVISION BY ZERO' in str(e) else '[PILOT ERROR]')
    assert out==expected,(lines,expected,out)

def gizmo_run(image,keys):
    from py65.devices.mpu65c02 import MPU
    mem=[0]*65536
    mem[0x2000:0x2000+len(image)]=image
    mem[0x1000:0x1004]=[0x20,0x00,0x20,0xea]
    cpu=MPU(memory=mem,pc=0x1000); cpu.sp=0xff
    incoming=deque(keys.encode('ascii')); out=[]
    for _ in range(1000000):
        if cpu.pc==0x1003:
            assert cpu.sp==0xff
            return ''.join(out)
        if mem[cpu.pc]==0:
            if cpu.a==2: out.append(chr(cpu.x))
            elif cpu.a==3:
                assert incoming,'Unexpected input request'
                cpu.a=incoming.popleft()
            else: raise AssertionError(('Unknown ABI call',cpu.a))
            cpu.pc+=2
        else: cpu.step()
    raise AssertionError('Instruction budget exhausted')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--host',type=Path)
    p.add_argument('--gizmo',type=Path)
    a=p.parse_args()
    for name,lines,answers,expected in CASES:
        reference(lines,answers,expected)
        if a.host:
            out=subprocess.check_output([str(a.host.resolve())],input=script(lines,answers,'\n').encode(),timeout=5).decode()
            check(out,expected,'host '+name)
        if a.gizmo:
            out=gizmo_run(a.gizmo.read_bytes(),script(lines,answers,'\r'))
            check(out,expected,'gizmo '+name,answers,gizmo=True)
        print('PASS',name)
if __name__=='__main__':main()
