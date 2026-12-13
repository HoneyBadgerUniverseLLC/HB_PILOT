# Nonblocking PILOT session

Shared GPLv3 C++17 line-session frontend for Vega/OS and Lyra/OS.
No OS-specific dependencies. Each console owns its own Session. Submit
one complete line at a time; an A instruction suspends until the next
line, and /ABORT or /QUIT cancels. The 4096-step limit applies across
input suspensions. RAM-only; no filesystem or network access.

The host test and 17-case conformance suite are run by qualification CI.
Vega and Lyra vendor identical copies; update them together from this
directory and record the upstream revision. Embedded UI and firmware
qualification are separate gates.
