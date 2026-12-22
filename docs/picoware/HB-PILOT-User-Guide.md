# HB PILOT 0.1.0 — User Guide

HB PILOT is a compact teaching-language interpreter inspired by James Temple's historical PILOT work. It is suitable for interactive lessons, quizzes and small numerical or text programs. This PicoWare port is an independent, bounded subset, not a full replacement for desktop HB PILOT.

## First session

Launch HB PILOT from the PicoWare custom applications list. Use Up/Down to choose an item, Enter/Center to select, and Back/Escape to return.

| Menu choice | What it does |
|---|---|
| Hello lesson | Prints a greeting; good first test |
| Quiz lesson | Asks 2 + 2; type 4 then Enter |
| Count lesson | Prints numbers from 1 through 5 |
| Edit program | Opens the current program in the line editor |
| Run current program | Runs whatever is currently in the editor |
| Save program | Writes the current program to the single saved slot |
| Load program | Reads the saved program into the editor |

Choosing a built-in lesson replaces the current in-memory program. Save your own work first.

## How to write your first lesson

Choose Hello lesson, then Back. Choose Edit program. Use Up/Down to select a line. Backspace removes the last character; typing adds characters at the end. Enter inserts a new line after the selected line (up to 24). F2 runs the editor contents. Back returns to the menu without running or saving.

Start with the first line selected. Press Enter to insert a blank line after it. Type exactly T:THIS IS MY FIRST LESSON and press F2. The output should include the new line. Back returns to the menu. Save the program or choose Run current program. To start an entirely different program, erase existing lines with Backspace, enter new commands, and leave unused lines empty. The editor does not have selection, delete-line or cursor-in-line editing.

The keyboard produces uppercase letters when typing; punctuation must map to the correct PicoWare button. Start with T: and E: to check the colon key.

## Input and output

When an input prompt appears, type an answer and press Enter. Backspace removes the last character. During program output, Back stops the current run and returns to the menu. When the menu is displayed, Back exits HB PILOT.

## Saving and recovery

Save program writes picoware/hbpilot.txt, replacing the previous saved program. Use Save only when you intend to replace that file. Load program validates the saved text; if there is no saved program it reports an error. For multiple lessons, back up and rename copies of the text file on a computer; restore a selected copy to that path using a safe SD workflow. Do not remove the SD card while writing.

## Common problems

- A blank editor line is allowed. Each non-empty line needs an uppercase command and colon (except a label prefix).
- An error identifies the line where execution stopped or a source validation issue. See the Programmer's Guide for grammar and examples.
- Check the file and storage if saving says Save failed. Back up before replacing existing content.
- If F2 is unavailable, return to the menu and choose Run current program. F1 is reserved by PicoWare.
- This build does not implement all historic or desktop PILOT commands.

Read the accompanying **HB PILOT Programmer's Guide** for the command set, language rules, examples and limits.
