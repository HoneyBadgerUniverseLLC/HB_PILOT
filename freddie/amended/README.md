# FREDDIE PILOT restoration
Original 6502 editor V3.0 (July 1981) and interpreter V4.0 (August 1981), James (Freddie) Temple.

Run with .venv/bin/python terminal.py for an empty editor, or --program restored/demo.pilot for a preloaded example. Add --run to enter the interpreter directly.

At the editor prompt, enter IT:HELLO 1981 and press Return, then IE: and Return. B displays the beginning; D01 moves down one line; K deletes the current line; P executes; M exits. Terminal input is line-buffered, not a cycle-accurate KIM terminal.

Preservation: archive contains the notebook photos; transcription/pages.txt retains the initial transcription. The loader removes a duplicated transcription pair at 0418 and preserves the missing 0787 byte as untranscribed. The gaps at 09AD-09AE and other undocumented locations remain unresolved. The editor end pointer is initialized to the actual end marker instead of the memory ceiling. A provisional patch at 039D-039E redirects the insert completion jump to 020A instead of 0329. Original bytes are retained. Startup/end messages are reconstructed placeholders. Monitor calls are emulated, not original ROM execution. Not all commands or edge cases are qualified; do not use as a production editor.

Run .venv/bin/python smoke.py for the six current tests.
