# HB PILOT 0.1.0 — Programmer's Guide for PicoWare

## 1. Introduction

HB PILOT Micro is designed to make interactive lesson programming possible on a small computer. Programs are plain text and run locally without a network. This guide is the specification of this particular bounded PicoWare interpreter, not a specification for 1981 PILOT, IEEE PILOT or the desktop HB PILOT distribution.

A program is a sequence of lines, executed top to bottom unless control jumps. Commands and variables are uppercase. The general syntax is COMMAND:argument. A blank line is ignored. No whitespace trimming or inline-comment syntax is provided; write syntax exactly as shown. Built-in samples can contain mixed-case display text, but keyboard-entered letters are uppercase. Press F2 in the editor or use Run current program.

## 2. Hello world

    T:HELLO, PICOWARE!
    E:

T prints a line, E ends the program. Expected display: HELLO, PICOWARE! followed by Program ended. A program can also end by reaching its final line.

## 3. Variables and arithmetic

The 26 numeric variables A–Z and 26 independent string variables A–Z start at zero and empty string respectively on each run. Numeric variables contain integers from 0 through 99. Numeric arithmetic wraps modulo 100; division truncates downward for supported non-negative operands before wrapping. Only one binary operation per expression is supported. Operands are a single uppercase numeric variable or a one- or two-digit decimal constant. No parentheses, unary minus, floating point, precedence, or multi-operator expressions. Do not put spaces inside expressions.

    C:A=10
    C:B=3
    C:C=A+B
    T:SUM = #C
    E:

Displays SUM = 13. Inside T text, #A expands a numeric variable and $A expands a string variable. The names after # and $ must be uppercase A-Z. For example, #A is a value substitution; A alone in a T line is ordinary text.

    C:A=99
    B:A
    T:#A
    Z:A
    E:

B increments a numeric variable with rollover; Z resets it to zero. This prints 0.

## 4. Reading and matching input

A: reads a general response into the last-answer buffer. A:#A reads a number 0–99 into numeric variable A. A:$A stores a string (up to 14 characters) in string variable A. Numeric and string inputs do not update the general-response buffer. The input echoed on display is limited to the session's 48-character input buffer.

    T:WHAT IS YOUR NAME?
    A:$A
    T:HELLO $A
    E:

M: compares the last general response against one or more comma-separated nonempty prefixes. Matching is case-sensitive, prefix-based (not exact equality), and whitespace is significant. For example, M:4 also matches 42. M:Y,YES accepts responses beginning with Y (including YES). Use the keyboard's uppercase letters in your match patterns. M sets a shared true/false match flag.

Y:COMMAND:argument executes the nested command only when the flag is true; N:COMMAND:argument only when it is false. They may wrap any supported command. The match flag starts false and stays unchanged until M or X changes it.

    T:WHAT IS 2 + 2?
    A:
    M:4
    Y:T:CORRECT!
    N:T:TRY AGAIN NEXT TIME.
    E:

Enter 4 to see CORRECT!, or 5 for the other response. To require exact numeric equality, use numeric input and X instead:

    T:WHAT IS 2 + 2?
    A:#A
    X:A=4
    Y:T:CORRECT!
    N:T:TRY AGAIN NEXT TIME.
    E:

A nonnumeric answer to A:#A reports an error and stops; the interpreter does not automatically re-prompt.

## 5. Comparisons, labels and loops

X compares two numeric operands using exactly one of =, <, >. It sets the same flag used by Y and N. There are no <=, >=, != or compound boolean operators.

A label is a single uppercase letter prefixed with % and followed by a colon, at the beginning of a line. It may precede a command, or stand alone. Labels are indexed before execution and must be unique. J jumps to the named label. Do not include % in a jump argument.

    C:A=1
    %L:T:COUNT #A
    B:A
    X:A<6
    Y:J:L
    E:

Expected: COUNT 1 through COUNT 5, followed by Program ended. Always provide an exit condition. A runaway program stops after the step limit; Back also exits the run.

## 6. Subroutines

U calls a label and pushes a return address. R: returns to the caller. Calls may nest up to 16 levels. E: ends the whole program. Prevent ordinary execution from falling through into a subroutine body by ending or jumping around it.

    T:START
    U:S
    T:FINISH
    E:
    %S:T:IN SUBROUTINE
    R:

Expected: START, IN SUBROUTINE, FINISH, Program ended.

## 7. Complete command reference

| Syntax | Meaning | Example |
|---|---|---|
| T:text | Print text; expand #variable / $variable | T:VALUE #A |
| A: | Read general response for M | A: |
| A:#v | Read a number into numeric variable | A:#A |
| A:$v | Read string into string variable | A:$A |
| M:text[,text...] | Match general response against prefixes | M:YES,Y |
| Y:command | Execute if match flag true | Y:T:OK |
| N:command | Execute if flag false | N:T:NO |
| C:v=operand | Assign numeric value | C:A=7 |
| C:v=operand op operand | Add, subtract, multiply, integer divide | C:A=A+2 |
| B:v | Increment modulo 100 | B:A |
| Z:v | Zero numeric variable | Z:A |
| X:operand cmp operand | Compare using =, <, > | X:A>4 |
| %L:command | Define label and optional command | %L:T:HELLO |
| J:L | Jump to label | J:L |
| U:L | Call label | U:L |
| R: | Return | R: |
| E: | End | E: |

Here v is a single uppercase variable A–Z; L is a single uppercase label; operand is a variable or decimal integer 0–99. op is one of + - * /; cmp is one of = < >. The notation in square brackets means optional text, not literal brackets.

## 8. Practice programs

### A small arithmetic tutor

    T:ENTER A NUMBER FROM 0 TO 9
    A:#A
    C:B=A*A
    T:YOUR SQUARE IS #B
    E:

Try 7 (49). The input routine itself allows up to 99, so inputs beyond 9 can wrap the result; the initial prompt is a voluntary range for this example.

### A two-choice lesson

    T:CHOOSE A OR B
    A:
    M:A
    Y:J:A
    T:YOU CHOSE SOMETHING ELSE
    E:
    %A:T:YOU CHOSE A
    E:

### A simple repeated question

    %Q:T:TYPE YES TO FINISH
    A:
    M:YES
    N:J:Q
    T:DONE
    E:

The interpreter's prefix matching means YESPLEASE also qualifies. Use a different command approach if exact validation is required.

## 9. Editor, file format and limits

Plain text, one command line per source line. When entering on a computer, use LF newlines and plain ASCII to match the editor's supported character set. Avoid a trailing blank line if you already have 24 lines. The editor appends and backspaces at end-of-line; arrows change selected row, Enter inserts a line below it, F2 runs, Back returns to the menu. Save and Load use picoware/hbpilot.txt. Saving replaces the prior slot; choosing a sample also replaces the in-memory editor contents. Each run starts fresh interpreter variables, label table, return stack and output.

| Resource | Limit |
|---|---|
| Source | 24 lines, 63 characters per line; overall validation cap 1800 characters |
| Numeric variables | 26 × 0–99 |
| String variables | 26 × 14 characters |
| Interactive answer | Up to 48 characters |
| Subroutine depth | 16 |
| Execution | 4,096 steps per run, including blank lines processed |
| Output history | Latest 30 lines, each capped at 120 characters; screen shows only the tail and horizontally clips long text |

No file I/O commands, graphics, sound, networking, arrays, comments, floating point, or full classic/desktop PILOT compatibility in this version.

## 10. Diagnostic messages

- Expected command: check uppercase command, colon and arguments.
- Unknown command: consult the command reference.
- Expected 0-99 / Bad operand / Bad assignment: use the numeric grammar documented above.
- Division by zero: choose a nonzero divisor.
- Unknown label / Duplicate label / Invalid label: check unique single-letter labels.
- No return address / Return stack full: check U and R pairing.
- Step limit: check the loop condition and finite execution.
- 24 lines, 63 chars each / Program too long: shorten source.
- Save failed / No saved program: verify storage and back up the previous file.

The interpreter can show errors instead of continuing. Back returns to the menu so you can correct the program and run again. Report reproducible examples and the exact error message to HBU.

HB PILOT Micro is distributed free under the MIT license. Copyright 1981–2026 James Temple and 2026 Honey Badger Universe LLC; see source notices and LICENSE.
