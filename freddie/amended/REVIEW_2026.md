# FREDDIE PILOT — December 11, 2026 review

Original editor V3.0 and interpreter V4.0 by James (Freddie) Temple, 1981.
The archive and initial transcription remain unchanged. terminal.py is the earlier restoration baseline. reviewed_terminal.py applies the separate reviewed_patches.py overlay. The latter is a proposed repair edition, not a claim about the exact original working bytes.

## Reconstructed intent

T/A/M/Y/N provide interactive lessons and branching conversations. X compares numeric variables; Z/B clear and increment counters. # and $ introduce numeric and string substitution. C implements packed decimal arithmetic with ESC-prefixed raw operands. J/U/R support labels and a separate return stack. Q appears intended for bounded pseudorandom values. Games or randomized lessons are plausible uses, not confirmed historical intent.

## Patch ledger
- 05DE/05E4/05EA, 05FF/0605/060B/0804, 0672: conditional dispatch and skip, supporting Y:T: and N:T: syntax as a reconstruction. Helpers at 08C0 and 08D0.
- 067E: matching replacement at 1000, beyond original 0A00–0FFF text buffer. Case-sensitive prefix matching with comma alternatives; final comma optional. This is an inferred behavior, not guaranteed original syntax.
- 0700,0737: return variable output to 0589 instead of 05B9. Numeric output tested; string substitution not fully qualified.
- 0779: transfer variable index into X before zeroing; uses original undocumented 0787 byte.
- 09A7: redirect multiplication to 08A0, using decimal decrement and modulo-100 arithmetic. The missing 09AD–09AE bytes are not invented in the transcription.
- Emulator wrapper guards scanner end, editor insertion ceiling, and return stack depth; these are host-side safety checks, not original 6502 routines.

## Open issues
String input/storage limits, random generator seeding and bound handling, historical literal encoding, numeric comparison, editor find/backspace/movement edge cases, historical message text, and all hardware ROM timing remain unqualified. The numeric table and return stack share page 08 with code; unrestricted variable indices are unsafe. This edition requires expansion RAM through the matching helper at 1000. Tests exercise a limited subset, not all possible programs.

Run .venv/bin/python -m unittest -v test_reviewed and .venv/bin/python smoke.py.
