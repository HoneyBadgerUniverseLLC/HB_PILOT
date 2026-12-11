# Honey Badger PILOT 0.1

A small Python programming environment inspired by James Temple's FREDDIE PILOT, written on a KIM-1 in 1981. Separate from the original restoration.

Run `python3 studio.py` for the desktop editor, or `python3 studio.py --run examples/welcome.pilot` for the command-line interpreter. Tkinter is required for the desktop application. No third-party Python packages are needed.

## Language
T: text (modern mode supports ${NAME} substitution)
A: optional variable name, input
M: comma-separated prefixes to match against the most recent answer
Y: / N: conditional statements, e.g. Y:T:Correct
%NAME: label, optionally followed by a statement
J: jump, U: call, R: return
Z: zero a variable, B: increment
C: arithmetic assignment, e.g. C:N=N+1
X: numeric comparison, e.g. X:N>=10
E: end, REM: comment

The 1981 subset is deliberately narrow: T, A, J, B, Z, E, with simple forms tested against the recovered emulator. No claim of full historical compatibility; the original conditional logic, numeric and string formatting and arithmetic extensions need further qualification. Modern syntax and behavior are new design choices. No license or publication selected yet.

Run `python3 -m unittest -v` for tests. This is a local development preview, not a published release.
