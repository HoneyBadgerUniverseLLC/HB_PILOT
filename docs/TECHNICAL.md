# Technical and preservation notes

## Original memory organization

| Address | Role |
|---|---|
| $0000–$00FF | Zero-page working variables |
| $0100–$01FF | 6502 stack and historical message storage |
| $0200 | Editor entry |
| $0500 | Interpreter entry |
| $0800 | Numeric storage region, with restrictions |
| $0A00–$0FFF | Program text |
| $1E5A | KIM character input |
| $1EA0 | KIM character output |
| $1E2F | KIM CR/LF |
| $1C4F | Monitor return |

The original listing is preserved as hexadecimal source grouped by notebook page and address. Gaps, overlaps and ambiguities are retained. Derived listings are identified as such. The [29 source photographs](../freddie/original/photos/README.md) are preserved unchanged, with individual SHA-256 checksums. Other notebook photographs remain local.

## Amended edition

The emulation loader corrects a transcription overlap separately. It supplies replacement startup messages and approximates monitor calls in a host terminal. reviewed_patches.py contains separately assembled 6502 repairs; v41.py adds BCD division. Additional memory beyond the original program text area is required. See REVIEW_2026.md and V41.md for the patch ledger and unresolved issues.

## Python edition

pilot.py implements the compiler and runtime; studio.py provides the Tkinter editor. Runtime I/O is injected, allowing deterministic tests. The original emulator is the reference for compatibility, not a substitute for testing the independent Python interpreter.

## Tests

From honey_badger, run `python3 -m unittest -v`. From freddie/amended, install requirements and run `python3 smoke.py` and `python3 -m unittest -v test_reviewed test_v41 test_compatibility test_v42 test_v42_parity`. Full hardware timing, complete historical command compatibility and all editor edge cases are not claimed.

Run python3 tools/verify_archive.py from the repository root to verify all 29 published photographs against the original full manifest. Nine additional manifest entries are intentionally not published.

The separate [V4.2 overlay](../freddie/amended/V42.md) relocates runtime storage and adds bounded string and random-number routines. It requires expansion RAM and is not yet hardware-qualified.
