# User's guide

## Honey Badger PILOT

Run `python3 honey_badger/studio.py` from the repository root. On systems where Tkinter is packaged separately, install the matching Python Tk package. The editor includes New, Open, Save, Run, Step and Stop. Output appears below the source; the status line shows execution progress and variables.

Enter:

```text
T:HELLO FROM PILOT
E:
```

Press Run. Use Step to advance one instruction at a time. Save a program as a .pilot text file. Run a program without the GUI using `python3 honey_badger/studio.py --run path/to/file.pilot`.

## FREDDIE PILOT

Create a virtual environment and install the pinned emulator dependency:

```sh
cd freddie/amended
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python v41.py
```

At the editor prompt, enter IT:HELLO, then IE:, each followed by Return. B shows the beginning, D01 moves down one line, K deletes a line, P runs the program and M exits. U01 moves up one line. The line-oriented host terminal is not an exact reproduction of the original KIM terminal; unqualified editor commands may misbehave.

Run the demonstration directly with `.venv/bin/python v41.py --run --program restored/math_quiz.pilot`. Enter two digits for numerical inputs (04, 24, 06). For the earlier restoration use terminal.py; for the reviewed edition use reviewed_terminal.py.

## Compatibility

The 6502 edition is the historical behavioral reference. The Python edition's native syntax is intended to support the same language concepts; its legacy option is currently a partial compatibility mode. Do not assume all machine-level behaviors or raw BCD literal encodings are identical until the cross-engine tests establish that.

### V4.2 repair preview

From freddie/amended run the demonstration with the same virtual environment:

    .venv/bin/python v42.py --run --program restored/v42_demo.pilot

See [V4.2 notes](../freddie/amended/V42.md) for memory requirements and new command syntax.

Honey Badger PILOT 1.0 offers three modes in Studio. For headless execution use python3 honey_badger/cli.py --run program.pilot --mode v42 (or modern or 1981). The --legacy alias selects the original narrow subset; --seed selects a deterministic V4.2 random seed. See [compatibility notes](COMPATIBILITY.md).

See [Studio guide](STUDIO.md) for debugger commands, input, breakpoints and recovery.
