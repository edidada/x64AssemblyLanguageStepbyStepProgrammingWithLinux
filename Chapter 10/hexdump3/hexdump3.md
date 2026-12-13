# `hexdump3.asm` — the dumper split across two object files

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `_start` |
| Link | freestanding, two objects: `ld -o hexdump3 hexdump3.o ../textlib/textlib.o` |
| CMake target | `ch10_hexdump3` |
| Test case | `ch10-hexdump3` |

The same dump as `hexdump2gcc`, with the procedures and data moved into a
**separate translation unit** (`textlib.asm`) and wired together with
`EXTERN`/`GLOBAL`. This is the book's introduction to real multi-file assembly
and to how a linker resolves symbols.

## What is in this file

```
EXTERN ClearLine, DumpChar, LoadBuff, PrintLine
EXTERN Buff, BuffLength
GLOBAL _start
```

Only the driver loop lives here: call `LoadBuff`, walk the buffer one byte at a
time calling `DumpChar`, print a line every 16 bytes, clean up with `PrintLine`
at EOF, then `sys_exit(60,0)`. Everything else — the line buffers, the lookup
tables and the four procedures — is in `../textlib/textlib.asm`.

## What the declarations mean

* `EXTERN` tells NASM "this symbol is defined elsewhere; emit a relocation". The
  linker fills in the address when it merges the two objects.
* `Buff` is **data**: `textlib.asm` reserves 16 bytes in `.bss` and exports the
  label. `BuffLength` is exported as `dq BUFFLEN`, i.e. a quadword **containing**
  16, not an assemble-time constant — the only way one module can hand a size to
  another.
* This file declares `BuffLength` but never reads it; the buffer length is
  implicit in `LoadBuff`'s `mov rdx,BUFFLEN` inside the library.

## Notes

* Freestanding: no libc, no `main`, exit through `sys_exit(60,0)`.
* The shipped listing had `GLOBAL _start:` — a stray colon after the name, which
  NASM rejects with a syntax error. It is `GLOBAL _start` here, the only edit to
  the file.
* Link order matters: `hexdump3.o` first, library second, because the library's
  symbols must be available to the object that references them. GNU `ld`
  resolves references found before the definition is read, so this order is the
  safe one.
* The library also exports `NewLines`, `DumpLength`, `ASCLength` and
  `FullLength`; the dumper uses only four procedures and one data item, which
  shows that an archive of exported symbols costs nothing when unused.

## Build and run

```bash
cmake --build build --target ch10_hexdump3
printf 'Hello, World!\n' | ./build/bin/ch10_hexdump3/hexdump3
```

Output is byte-identical to `hexdump2gcc`:

```
 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00 |Hello, World!...|
```
