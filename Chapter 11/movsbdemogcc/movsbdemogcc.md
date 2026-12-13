# `movsbdemogcc.asm` — `REP MOVSB` on overlapping source and destination

| | |
| --- | --- |
| Chapter | 11 |
| Entry point | `main` |
| Link | none — assembled only, this is a debugger exercise |
| CMake target | `ch11_movsbdemogcc` |
| Test case | none (assemble only) |

Moves the 13 bytes of `'abcdefghijklm '` one slot **upward** in memory and then
writes a space into slot 0. Source and destination overlap, so the transfer has
to count down; the listing exists to show what happens when `DF` decides whether
that is true.

## What it does

```
EditBuff: db 'abcdefghijklm '     ; 14 bytes, index 0..13
BUFFLEN   equ $-EditBuff          ; 14, never used
ENDPOS    equ 12                  ; 0-based index of the last visible char
INSRTPOS  equ 1

std                               ; DF = 1: count down
mov rbx,EditBuff
mov rsi,EditBuff+ENDPOS           ; index 12, 'm'
mov rdi,EditBuff+ENDPOS+1         ; index 13, the trailing space
mov rcx,ENDPOS-INSRTPOS+2         ; 12-1+2 = 13 bytes
rep movsb                         ; copy downhill, high index first
mov byte [rbx],' '                ; overwrite index 0
```

After the move, index *n* holds what used to be at index *n−1*, for *n* = 1…13:
the string becomes `"aabcdefghijklm"`. The final store then replaces index 0
with a space, so the buffer reads `" abcdefghijklm"` — the original trailing
space has been pushed off the end.

## Why `STD`

`RSI` and `RDI` point into the *same* buffer with `RDI > RSI`. Copying forward
(`DF = 0`) would write to index 13 first, then 14, 15 … walking **past the end of
the buffer** while the source bytes it still needs sit at indices 12, 11, … —
thirteen bytes of garbage written beyond `EditBuff`. Counting down means each
source byte is read before its own slot is overwritten, and the whole operation
stays inside the array.

Getting the direction wrong is not a cosmetic bug: it corrupts memory the
program does not own.

## Notes

* `std` is never undone. `main` ends without a `cld`, so every later string
  instruction in the same process would run backwards. Every other routine in
  the book opens with `cld` for exactly this reason; this listing is the
  cautionary example.
* `mov rbx,EditBuff` before the copy remembers the insert point, because `RDI`
  is left past the end of the moved block afterwards.
* `ENDPOS-INSRTPOS+2` is a **count**, not an address: 13 bytes covers indices
  1…13. The listing's own comment makes that point.
* `BUFFLEN equ $-EditBuff` is declared and never referenced.
* There is no `ret`. The last instruction is a bare `nop`, so outside `gdb`
  execution falls through into whatever the linker placed next. That is why the
  CMake target only assembles the file (`asm_object`) and the test suite has no
  case for it.
* `mov rbp,rsp` at the top gives the debugger a frame without the matching
  `push rbp`.

## Build

```bash
cmake --build build --target ch11_movsbdemogcc
```

In `gdb`, break on the second `nop` and run `x/14cb &EditBuff` to see
`" abcdefghijklm"`.
