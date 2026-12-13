# HB PILOT 1.0 native portability preview

Gizmo/OS: native 65C02 assembly. Pico/OS: freestanding ARM Thumb C,
with a host-buildable console adapter. Neither target embeds Python.

Both implement a bounded portable dialect: 24 source lines, 63 characters
per line, uppercase A-Z numeric variables (00..99), 16 return addresses,
4096 execution steps, and T/A/M/Y/N/J/U/R/Z/B/C/X/Q/E commands. Arithmetic
accepts one- or two-digit decimal literals and wraps modulo 100; division
is integer division. This is a subset inspired by FREDDIE V4.2, not
complete V4.2 compatibility. A:$A and T:$A support strings up to 14 characters; Q:nn stores a deterministic random integer from zero to nn minus one in #Z.

At the console enter source one line at a time. /RUN executes, /LIST
lists, /DROP removes the last line, /NEW clears, /QUIT returns. The Gizmo
editor also recognizes Escape/Ctrl-C. Source is RAM-only.

## Build from the HB_PILOT root

    mkdir -p build/ports
    cc -std=c11 -Wall -Wextra -Werror -DPILOT_HOST ports/pico/pilot.c -o build/ports/pilot-host

Set PICO_OS and GIZMO_OS to absolute paths to the respective SDK checkouts.

    make -C "$PICO_OS/tools/sdk" APP=pilot APP_NAME="HB PILOT" APP_SRC="$PWD/ports/pico/pilot.c" BUILD_DIR="$PWD/build/ports/pico" APP_CFLAGS="-fno-jump-tables -fno-tree-switch-conversion" bite

The resulting build/ports/pico/pilot.bite is a native launcher application.
Copy to /apps/ on a test microSD only after reviewing the image.

    HB_PILOT="$PWD"
    (cd "$GIZMO_OS" && sh sdk/build-app.sh "$HB_PILOT/ports/gizmo/pilot.s" pilot 1.0.1)

Alternatively pass the absolute HB_PILOT source path to build-app.sh.
The Gizmo SDK creates build/sdk/pilot.gpk and pilot.bin. Export the
verified GPK using the SDK's export-raw command before loading PILOT.BIN.

## Qualification

    python3 -m pip install -r freddie/amended/requirements.txt
    python3 ports/tests/conformance.py --host build/ports/pilot-host --gizmo "$GIZMO_OS/build/sdk/pilot.bin"

The shared suite compares Python V4.2 logical output (decimal literals
translated to initialized variables), host C output, and compiled 65C02
output using py65 with a mocked Gizmo console ABI. This is not a full
kernel-loader or hardware test. The Gizmo kernel bus model currently
rejects STZ (opcode 9C) in the app; full loader execution remains open.
The Pico ARM image was built and packed, not executed on a PicoCalc.
The freestanding linker may warn about a combined writable/executable
segment, consistent with the SDK's single app image. No device was flashed.

The ports are GPLv3 licensed. OS SDKs remain external dependencies.
