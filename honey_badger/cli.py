"""Headless command line runner; Tkinter is not required."""
import argparse
from pathlib import Path
import sys
from pilot import PilotError
from freddie import create_machine
from version import VERSION

def main(argv=None):
    p=argparse.ArgumentParser(description='Honey Badger PILOT '+VERSION)
    p.add_argument('--version',action='version',version=VERSION)
    p.add_argument('--run',type=Path,required=True)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument('--mode',choices=('modern','1981','v42'),default='modern')
    modes.add_argument('--legacy',action='store_true',help='Alias for --mode 1981')
    p.add_argument('--seed',type=int,default=165)
    p.add_argument('--max-steps',type=int,default=100000)
    a=p.parse_args(argv)
    try:
        create_machine(a.run.read_text(),mode='1981' if a.legacy else a.mode,
                       seed=a.seed,max_steps=a.max_steps).run()
    except (PilotError,OSError,UnicodeError) as e:
        print(e,file=sys.stderr)
        return 1
    return 0

if __name__=='__main__':
    sys.exit(main())
