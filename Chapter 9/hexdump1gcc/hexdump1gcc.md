# `hexdump1gcc.asm` — hex dump, first version

| | |
| --- | --- |
| Chapter | 9 |
| Entry point | `main` |
| Link | libc: `gcc hexdump1gcc.o -o hexdump1gcc -no-pie` |
| CMake target | `ch09_hexdump1gcc` |
| Test case | `ch09-hexdump1gcc` |

Reads 16 bytes at a time from stdin and prints one line of hex byte pairs. No
ASCII column, no offsets — just the chapter's point: getting a binary value into
printable form using a lookup table and index arithmetic.

## What it does

1. `sys_read(0, Buff, 16)`; `mov r15,rax` keeps the byte count.
2. For each byte index `rcx`:
   * `lea rdx,[rdx*2+rdx]` computes `rcx * 3`, the offset of that byte's slot
     inside the 48-character line template.
   * `mov al,byte [rsi+rcx]` loads the byte, `mov rbx,rax` keeps a second copy.
   * low nybble → `and al,0Fh`, `mov al,byte [Digits+rax]`, stored at
     `[HexStr+rdx+2]`.
   * high nybble → `shr bl,4`, `mov bl,byte [Digits+rbx]`, stored at
     `[HexStr+rdx+1]`.
3. The whole 49-byte line — 48 characters plus the `LF` — goes out with one
   `sys_write`.

## Data

```
HexStr: db " 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00",10
HEXLEN  equ $-HexStr        ; 49
Digits: db "0123456789ABCDEF"
```

The template is poked in place: the characters `0` are placeholders that are
overwritten every pass, so no formatting work is done per line beyond the two
table lookups per byte.

## Notes

* `jna Scan` jumps while `rcx <= r15`, so with `n` bytes read the loop runs one
  extra time and dumps **the byte after the data**. On a fresh process that byte
  is 0, so `Hello, World!\n` (14 bytes) prints slot 14 as `00` while slot 15 is
  still the template's untouched `00` — that is the two trailing pairs in the
  expected output. For a full 16-byte block the extra pass has `rdx = 48`, so it
  writes at `HexStr+49` (the `LF`) and `HexStr+50` (the first byte of
  `Digits`) — a latent bug in the listing. The test feeds 14 bytes so the wrong
  write stays inside the line.
* `shl`/`add` (commented out) and `lea` do the same multiply by three; the
  `lea` form is one instruction instead of two, and it is the textbook's
  introduction to `LEA` as an arithmetic instruction.
* `mov rbx,rax` before the nybble work keeps the original byte alive because
  `and al,0Fh` destroys it.
* `Done:` is a `ret`, so the exit status is whatever `rax` holds after the final
  `sys_read`.

## Build and run

```bash
cmake --build build --target ch09_hexdump1gcc
printf 'Hello, World!\n' | ./build/bin/ch09_hexdump1gcc/hexdump1gcc
```

```
 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00
```
