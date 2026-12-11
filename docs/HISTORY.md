# From FREDDIE PILOT to Honey Badger PILOT

## Summer 1981

James Temple, known as Freddie at the time, was fifteen years old and on summer vacation from high school. His father owned a KIM-1, a small 6502 computer. At first, programming meant entering machine instructions directly in hexadecimal. His father taught him two's-complement arithmetic and wrote an assembler and disassembler, making development considerably easier.

Freddie had already experimented with a mathematics quiz. The 6502 lacked multiplication and division instructions, so he wrote his own decimal-mode arithmetic routines using repeated addition and subtraction.

He then developed FREDDIE PILOT, an interactive programming language with a separate editor and interpreter. The surviving notebook sheets identify editor V3.0 (July 27, 1981) and interpreter V4.0 (August 22, 1981). The editor began at $0200 and the interpreter at $0500. The program used the KIM-1 monitor for terminal input and output.

The surviving listings show a language intended to support interactive text, input, matching, conditional execution, variables, arithmetic, branches and subroutines. Some planned extensions were unfinished. The earliest versions and original flowcharts have not been recovered. Amateur-radio software was another project in the same notebook collection.

## Super PILOT

Years later, James returned to the idea with Super PILOT. His recollection is that the earliest version combined a small text editor with a simple interpreter, and later iterations became more substantial. The aim was to bring FREDDIE PILOT into a contemporary programming environment.

Super PILOT is an important intermediate chapter, not a replacement for the 1981 source. Precise dates, version numbers and a complete inventory of its capabilities remain to be documented from its surviving source.

## December 2026: restoration

Photographs of the original handwritten notebook enabled a reconstruction of the editor and interpreter. On December 11, 2026, both executed in a 6502 emulator again. The editor could create a program and transfer control to the interpreter. The original code was preserved separately from repairs, including fixes for conditional execution, matching, arithmetic and variable handling.

FREDDIE PILOT V4.1 adds decimal division by repeated subtraction: the same approach James remembered using in his earlier mathematics quiz. It is a modern reconstruction in the spirit of 1981, not a newly discovered historical release.

## Honey Badger PILOT

Honey Badger PILOT takes up the original intention behind Super PILOT: an up-to-date FREDDIE PILOT, rather than an unrelated implementation of a generic PILOT dialect. It uses Python, provides a contemporary desktop editor and debugger, and is being developed with backward compatibility with the amended 6502 edition as a central goal.

The three editions coexist. The original is an archival record, the amended edition explores what might have happened had development continued in 1981, and the Python edition is the living successor.

## Sources and interpretation

This account is based on James Temple's recollections and the recovered handwritten listings. Dates for the two surviving versions come from their notebook headings. Descriptions of unfinished features and the intended scope of the language are interpretations of the recovered instructions, not claims of fully working 1981 functionality. The [29 original FREDDIE PILOT source photographs](../freddie/original/photos/README.md) are preserved in this repository with checksums. Other notebook material remains in the author's local archive.
