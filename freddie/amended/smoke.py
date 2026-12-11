from terminal import Terminal
def run(name,program,entry,keys,expected,status):
    t=Terminal(program,entry,keys)
    try:
        actual=t.run()
        out=''.join(t.out)
        assert actual==status,(actual,status)
        assert expected in out,(expected,out)
        print('PASS',name,'steps',t.steps,'output',repr(out))
        return True
    except Exception as e:
        print('FAIL',name,str(e),'PC',hex(t.cpu.pc),'output',repr(''.join(t.out))[:400])
        return False
results=[
run('original editor prompt','',0x200,'','>','input'),
run('original interpreter T/E','T:HELLO FREDDIE\nE:',0x500,'','HELLO FREDDIE','monitor'),
run('editor B then P','T:HELLO FROM EDITOR\nE:',0x200,'BP','HELLO FROM EDITOR','monitor'),
run('editor insert and execute','',0x200,'IT:HELLO 1981\rIE:\rP','HELLO 1981','monitor'),
run('editor clear and create','',0x200,'\x03IT:HELLO 1981\rIE:\rP','HELLO 1981','monitor'),
run('editor navigate','',0x200,'IT:HELLO 1981\rIE:\rBD01P','HELLO 1981','monitor')
]
raise SystemExit(0 if all(results) else 1)
