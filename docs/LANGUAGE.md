# Language reference

Statements use COMMAND:argument. Labels begin with %. The modern Python edition is case-insensitive for command names and labels.

| Command | Purpose | Python example |
|---|---|---|
| T | Type text | T:HELLO |
| A | Accept input | A:NAME |
| M | Match comma-separated prefixes | M:YES,Y |
| Y | Execute on successful condition | Y:T:OK |
| N | Execute on failed condition | N:T:NO |
| J | Jump | J:LOOP |
| U | Use a subroutine | U:SUB |
| R | Return | R: |
| E | End | E: |
| Z | Zero a variable | Z:N |
| B | Increment a variable | B:N |
| C | Compute | C:N=N+1 |
| X | Compare numbers | X:N>=10 |
| REM | Comment | REM:NOTE |
| Q | Bounded random integer (modern syntax) | Q:N=10 |
| S | String assignment (modern extension) | S:NAME=FREDDIE |

Modern variables can have names and are substituted with `${NAME}`. C supports integer expressions with parentheses, unary signs, and standard precedence (+, -, *, /); division uses integer floor division. Q:NAME=BOUND returns an integer from zero through BOUND minus one. S:NAME=TEXT stores text with variable substitution. These are modern-mode semantics, not claims about the historical Q routine. X compares integer expressions using =, !=, <, >, <= and >=. A missing numeric variable defaults to zero. The runtime reports invalid commands, missing labels, division by zero and return-stack underflow.

The 6502 dialect uses single-character variable identifiers, packed BCD numeric values, # and $ references, and ESC-prefixed literal bytes. V4.1 division produces an integer quotient and a remainder in zero-page address $19. Its arithmetic is limited to two decimal digits. The amended edition documents matching, string handling and random generation limitations in REVIEW_2026.md and V41.md. Not all modern syntactic extensions are part of the original language.
