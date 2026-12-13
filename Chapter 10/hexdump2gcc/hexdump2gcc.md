# `hexdump2gcc.asm` — hex dump with an ASCII column, as procedures

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `main` |
| Link | libc: `gcc hexdump2gcc.o -o hexdump2gcc -no-pie` |
| CMake target | `ch10_hexdump2gcc` |
| Test case | `ch10-hexdump2gcc` |

The full dumper in one file: 16 bytes per line, each byte printed as two hex
digits **and** echoed in a `|…|` ASCII column. Built from four procedures so the
same code can be split across modules in `hexdump3`.

## The procedures

| Routine | Job |
| --- | --- |
| `LoadBuff` | `sys_read(0, Buff, 16)`; returns the count in **`R15`**, zeroes `RCX` |
| `DumpChar` | pokes one byte (in `RAX`) at position 0–15 (in `RDX`) into both halves of the line |
| `ClearLine` | calls `DumpChar` 16 times with value 0 to reset the line |
| `PrintLine` | one `sys_write` of the 66-byte `DumpLine`+`ASCLine` record |

`DumpChar` does two things per byte:

* ASCII column: `mov bl,[DotXlat+rax]` — the 256-byte table maps printables to
  themselves and everything else (including all of `80h`–`FFh`) to `.`;
  `mov [ASCLine+rdx+1],bl`.
* Hex column: `lea rdi,[rdx*2+rdx]` gives `rdx*3`; the low nybble is looked up in
  `HexDigits` and stored at `[DumpLine+rdi+2]`, the high nybble (after
  `shr rbx,4`) at `+1`.

## Data layout

```
DumpLine: db " 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 "   ; 49 bytes
DUMPLEN   equ $-DumpLine
ASCLine:  db "|................|",10                              ; 17 bytes
ASCLEN    equ $-ASCLine
FULLLEN   equ $-DumpLine                                          ; 66
```

Because the two are adjacent, one `sys_write` of `FULLLEN` characters sends a
complete line. `DumpLine` must be exactly 49 bytes for the `rdx*3` arithmetic to
line up with the `" XX"` slots (slot 15 lands at offset 45, its two digits at 46
and 47, and byte 48 is the trailing space), and `ASCLine` must be exactly 17 for
the ASCII characters to land under their hex pairs.

## Main loop

```
call LoadBuff ; EOF → Exit
Scan: byte = Buff[rcx]; position = total & 0Fh; call DumpChar
      inc rsi / inc rcx; if rcx >= r15 → call LoadBuff, EOF? → Done
modTest: if (rsi & 0Fh) == 0 → PrintLine, ClearLine, back to Scan
Done: PrintLine          ; the final short line
```

`RSI` is the *total* byte counter across all buffers, and its low four bits are
what decides when a line is complete — that is why `ClearLine` and `PrintLine`
work on a fixed 16-slot record instead of tracking an index.

## Notes

* A byte value of 0 coming from the file is dumped as `00` and `.` like any
  other non-printable; there is no "unused slot" distinction between a real NUL
  and an unfilled position.
* **The loop overruns a short final buffer.** After the last byte of an
  incomplete block, `cmp rcx,r15` falls through to `.modTest`, and when
  `rsi & 0Fh` is nonzero that path jumps straight back to `Scan`, which reads
  `Buff+rcx` again — with `RCX` now equal to `R15`. Every extra iteration reads
  the .bss zero tail of `Buff` until the counter hits the next multiple of 16.
  With 14 bytes of input that is two stray bytes, visible in the golden output
  as the trailing `00 00` and the two dots after `World!`. A 16-byte block does
  **not** produce an extra line: `rcx == r15` is handled first, and a
  `LoadBuff` that returns 0 jumps to `Done`, so the full line is printed once.
* `Done` prints the final (possibly incomplete) line without resetting it, which
  is why the leftovers of the last `ClearLine` plus the stray reads show up there.
* `PrintLine` pushes `RAX, RBX, RCX, RDX, RSI, RDI` because `sys_write` uses all
  of them.
* `ClearLine` counts down with `sub rdx,1` / `jae .poke` instead of `dec`/`jnz`
  because `DEC` leaves `CF` alone but `SUB` sets it, letting `jae` test both "not
  below zero" and the borrow in one jump.
* `main` ends with `mov rsp,rbp` / `ret`, so the exit status is leftover `rax`.

## Build and run

```bash
cmake --build build --target ch10_hexdump2gcc
printf 'Hello, World!\n' | ./build/bin/ch10_hexdump2gcc/hexdump2gcc
```

```
 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00 |Hello, World!...|
```
