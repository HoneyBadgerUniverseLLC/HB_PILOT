# Honey Badger PILOT Studio 0.4

Launch from the repository root:

    python3 honey_badger/studio.py

The Studio has an editor, terminal, variable inspector and return-stack
view. Select modern, 1981 or v42 in the language selector.

| Command | Function |
|---|---|
| Run / F5 | Start a new execution |
| Continue / F8 | Resume a paused program |
| Pause | Pause at the next instruction |
| Step / F10 | Execute a single instruction |
| Stop | End the debug session |
| Click line number / F9 | Toggle a breakpoint |

Breakpoints stop before executing the selected source line. Editing source
or changing the language mode ends the current session. Input is entered
in the terminal's input field and submitted with Return or Send; it does
not block the graphical event loop. After input requested during a single
step, the debugger remains paused.

The Edit menu contains Find and Replace All. The Examples menu opens
sample programs, and Help opens the language reference.

Unsaved changes are snapshotted locally after a short editing delay in
~/.hb-pilot/recovery.json. On restart, Studio offers to recover a copy.
Use Save As to keep the recovered text. Recovery never overwrites the
original program, and explicit Save or Discard clears the snapshot.
Recovery is intended for one Studio instance per user; it is not a
version history or backup service.

Headless debugger and recovery tests run with the interpreter tests.
Tk integration tests exercise real widgets when a display is available
and otherwise skip. Physical KIM-1 compatibility is a separate task.
