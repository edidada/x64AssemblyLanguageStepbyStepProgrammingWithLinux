# `textlibgcc.asm` — the include-only twin of `textlib.asm`

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | none — include-only |
| Link | never linked; assembled alone only to check syntax |
| CMake target | `ch10_textlibgcc` |
| Test case | none |

The same library as `textlib.asm`, with one structural difference: **no `GLOBAL`
directives**. It is designed to be pasted into a program with
`%INCLUDE "textlibgcc.asm"` (see `hexdump3gcc.asm`), so every label and every
byte of data becomes part of that program instead of a separate module.

## Contents

| Item | Role |
| --- | --- |
| `Buff` (`resb 16`) | read buffer; `BUFFLEN equ 10h` |
| `DumpLine` (49 bytes) | `" 00 … 00 "` hex template |
| `ASCLine` (17 bytes) | `|................|` plus `LF` |
| `HexDigits` | nybble → character |
| `DotXlat` (256 bytes) | printable-or-`.` translation |
| `ClearLine` | 16 × `DumpChar(0, slot)` |
| `DumpChar` | pokes one byte into both halves of the line |
| `PrintLine` | `sys_write` of 66 bytes |
| `LoadBuff` | `sys_read` 16 bytes, count in `R15` |

No `DumpLength`/`FullLength`/`BinDigits` here: those exist in `textlib.asm` only
to demonstrate exporting data across modules, and `%INCLUDE` needs no exports.

## Notes

* NASM accepts labels without a colon when the next token on the line is a data
  directive (`DumpLine db …`, `Buff resb BUFFLEN`), which is how this file is
  written throughout. The Errata's Chapter 8 note — "the names of the variables
  in the definitions must each be followed by a colon" — is the book telling you
  to write `DumpLine:` anyway; both forms assemble, but the colon makes it
  obvious at a glance that the identifier is a label and not part of a string.
* The file's own header says it "cannot be assembled by itself, as SASM does not
  support separate assembly". In this repository it *is* assembled on its own
  (`ch10_textlibgcc`), purely so a broken move or a typo fails the build even
  though nothing links it.
* `FULLLEN equ $-DumpLine` is evaluated after `ASCLine`, giving 66 = 49 bytes of
  hex template plus the 17-byte ASCII half with its `LF`.

## Build

```bash
cmake --build build --target ch10_textlibgcc
```

To see how it is consumed, read
[`../hexdump3gcc/hexdump3gcc.md`](../hexdump3gcc/hexdump3gcc.md).
