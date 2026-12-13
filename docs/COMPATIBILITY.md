# Language compatibility (HB PILOT 1.0)

The modern Python runtime has three explicit modes. The independent V4.2
engine does not import py65 or call the historical emulator.

| Capability | 1981 subset | V4.2 mode | Modern |
|---|---|---|---|
| T, A, E, J, B, Z | Narrow tested forms | Supported | Supported |
| M, Y, N, U, R | Not qualified | Tested forms | Supported |
| C, X | Not qualified | Packed decimal subset | Integer expressions |
| #A and $A output | Not qualified | Supported A-Z | Use modern interpolation |
| Q | Not qualified | Q:nn, result #Z | Q:NAME=BOUND |
| S | Not qualified | Not supported | String assignment |

V4.2 mode accepts uppercase ASCII source and single-letter A-Z variable
names and labels. Numeric values wrap modulo 100. Division has a separate
remainder; strings are limited to 14 characters and plain answers to 48.
Use two ASCII digits for numeric input. Q:01 through Q:99 is reproducible
with the same seed (1..255, default 165). The modern engine is unchanged.

Differential tests compare nonempty logical output lines, not KIM monitor
control bytes, timing, blank-line formatting, or raw memory. Tests include
arithmetic, wraparound, string bounds, comparison, case-sensitive matching,
branches, subroutines and seeded random sequences. Input is line-oriented;
the physical monitor consumes two characters for numeric input.

Raw ESC+BCD literals are accepted only when representable in ASCII source
without CR/LF ambiguities. Use numeric input or variables otherwise.
Malformed syntax is rejected by the Python implementation; historical
error behavior, editor commands, arbitrary variable indexes, whitespace,
escape sequences and hardware timing are outside the compatibility claim.
