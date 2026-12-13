# HB PILOT 1.0.1 release scope

Version 1.0.1 is the LLC/GPLv3 licensing update to 1.0.0. Original MIT grants and CC BY 4.0 archive licensing remain intact. See NOTICE.md.

The desktop interpreter, Studio and command-line runner are the stable
release targets. Python 3.10+ is required for source execution; Tk is
required for Studio. The macOS application is an unsigned/not-notarized
distribution (PyInstaller may apply an ad-hoc signature). Windows and
Linux users can run the source edition; no native installer is claimed.

FREDDIE PILOT 1981 and the separate V4.2 machine-code restoration remain
preserved historical editions. V4.2 compatibility is qualified for the
documented subset, not arbitrary source or physical KIM monitor timing.

The Gizmo/OS and Pico/OS binaries are optional native previews. They
support two-digit arithmetic, 14-character strings and deterministic
random numbers in addition to the portable console dialect. Physical
device execution and native filesystem persistence remain open. No
firmware changes or device flashing are necessary for the desktop release.

## Qualification commands

From the repository root:

    cd honey_badger && python3 -m unittest -v
    cd ../freddie/amended
    python3 -m pip install -r requirements.txt
    python3 -m unittest -v test_reviewed test_v41 test_compatibility test_v42 test_v42_parity
    python3 smoke.py
    cd ../..
    python3 tools/verify_archive.py
    cc -std=c11 -Wall -Wextra -Werror -DPILOT_HOST ports/pico/pilot.c -o /tmp/pilot-host
    python3 ports/tests/conformance.py --host /tmp/pilot-host

Native cross-build instructions are in ports/README.md.

## Desktop distribution

Build on the target Mac with Python, Tk and PyInstaller 6.16.0:

    python3 -m pip install pyinstaller==6.16.0
    sh tools/build_desktop.sh
    "build/desktop/HB PILOT.app/Contents/MacOS/HB PILOT" --self-test

The smoke test verifies startup, bundled resources, modern execution and
V4.2 terminal interaction. The source archive includes the full historical
collection. No network services or accounts are needed to run the app.
