# Lessons

Each program is a complete example for the modern Python interpreter unless noted.

## 1. A first program
```text
T:HELLO, WORLD!
E:
```
T prints a line. E ends the program.

## 2. Input and a response
```text
T:What is your name?
A:NAME
T:Hello, ${NAME}!
E:
```

## 3. Matching
```text
T:Do you like computers?
A:
M:YES,Y
Y:T:Excellent!
N:T:Give PILOT a try.
E:
```
M tests the most recent answer. Y and N execute a nested statement based on the result.

## 4. Arithmetic
```text
C:COUNT=24/6
T:Result: ${COUNT}
E:
```

## 5. Labels and subroutines
```text
U:GREETING
T:Back in the main program.
E:
%GREETING:T:Hello from a subroutine.
R:
```

## 6. A loop
```text
Z:N
%LOOP:B:N
T:${N}
X:N<5
Y:J:LOOP
E:
```

## 7. The original mathematics quiz

Run the historical V4.1 demonstration from freddie/amended/restored/math_quiz.pilot. It uses numeric input, conditional feedback, and the new 6502 decimal division routine. Compare its output with the modern arithmetic example. The original binary-coded decimal operands are not ordinary printable decimal text.
