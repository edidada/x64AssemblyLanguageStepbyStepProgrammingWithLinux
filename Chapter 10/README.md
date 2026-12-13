# Chapter 10 — Macros, procedures and libraries

The chapter where the same console and hex-dump machinery is built three ways:
inline macros, local procedures, and code pulled in from a separate library.
It also holds the first real multi-file link in the book.

## Programs

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| `eatmacro/eatmacro.asm` | `%macro` versions of `ClrScr`, `GotoXY`, `WriteCtr`, `WriteStr`, `WaitEnter`, `ExitProg`. Centres a 13-character ad on row 12, parks the cursor at 1,23 for a prompt, waits for Enter. Freestanding `_start` | `ch10_eatmacro` | `ch10-eatmacro` |
| `eattermgcc/eattermgcc.asm` | The same screen output written as `call`ed procedures with the text address in `RSI` and length in `RDX`; links against glibc and returns through `ret` | `ch10_eattermgcc` | `ch10-eattermgcc` |
| `hexdump2gcc/hexdump2gcc.asm` | The Chapter 9 dumper rebuilt from four procedures in one file: `ClearLine`, `DumpChar`, `PrintLine`, `LoadBuff`. Adds the ASCII column through `DotXlat` and prints a line per 16 bytes plus a final partial line | `ch10_hexdump2gcc` | `ch10-hexdump2gcc` |
| `hexdump3/hexdump3.asm` + `textlib/textlib.asm` | The same dumper split across two translation units, wired together with `EXTERN`/`GLOBAL`; linked freestanding with `ld` in the book | `ch10_hexdump3` | `ch10-hexdump3` |
| `hexdump3gcc/hexdump3gcc.asm` | The same code as a single unit: `%INCLUDE "textlibgcc.asm"` pastes the library in at assembly time (the SASM way), then links with glibc | `ch10_hexdump3gcc` | `ch10-hexdump3gcc` |
| `newlines/newlinestest.asm` | `Newlines`: send 1–15 line feeds with one `sys_write`, taking the count in `RDX` and the characters from an `EOLs` table defined inside `.text` | `ch10_newlinestest` | `ch10-newlinestest` |
| `textlib/textlib.asm` | The separate library: exports `Buff`, `DumpLine`, `ASCLine`, `HexDigits`, `BinDigits`, `ClearLine`, `DumpChar`, `NewLines`, `PrintLine`, `LoadBuff` | `ch10_textlib` | linked into `ch10_hexdump3` |
| `textlibgcc/textlibgcc.asm` | Include-only twin of the above, with no `GLOBAL`s, for `%INCLUDE` | `ch10_textlibgcc` | assembled only |

## Details worth noticing

* **Data layout matters more than code.** `DumpLine` (`" 00 00 … 00 "`, 48
  bytes) is immediately followed by `ASCLine` (`"|................|"`, `LF`), so
  the two halves can be printed as one 65-byte record with a single
  `sys_write`. `DumpChar` pokes at `DumpLine+rdx*3` and `ASCLine+rdx+1`, which
  is why `rdx` is the byte's position 0–15.
* **`FULLLEN` is a difference of addresses**, not a count: `$-DumpLine` is
  evaluated where `ASCLine` ends, giving 48 + 17 = 65.
* `hexdump3.asm` declares `EXTERN Buff, BuffLength` and calls into `textlib`;
  the library exports `BuffLength` as a *quadword of data* (`dq BUFFLEN`)
  rather than an assembler equate, which is how a real object file hands a
  constant to another module.
* That listing shipped with `GLOBAL _start:` — a stray colon, which NASM
  rejects. It is `GLOBAL _start` here; that is the only edit to the file.
* `eatmacro` and `eattermgcc` produce byte-identical output; the chapter's
  point is that the macro version repeats the code at every call site and the
  procedure version does not. Both centre with `(80 - strlen) / 2`, so a
  13-character message lands in column 33.
* `WaitEnter` in `eatmacro` issues `sys_read` with whatever `RSI`/`RDX` the
  previous macro left behind. It is sloppy but harmless: the read either
  returns 0 at EOF or fails with `EFAULT`, and the program exits either way.

## Building just this chapter

```bash
cmake --build build --target ch10_hexdump3 ch10_hexdump3gcc ch10_textlib
ctest --test-dir build -R ch10 --output-on-failure
```
