# `showchargcc.asm` — an ASCII chart drawn with `STOSB` and no `REP`

| | |
| --- | --- |
| Chapter | 11 |
| Entry point | `main` |
| Link | libc: `gcc showchargcc.o -o showchargcc -no-pie` |
| CMake target | `ch11_showchargcc` |
| Test case | `ch11-showchargcc` |

Fills a 81 × 25 RAM buffer that stands in for a text-mode screen: clear it to
spaces with `REP STOSB`, write a `1234567890…` ruler, then lay out 224
characters of an ASCII chart 32 per row using `STOSB` **without** `REP`. One
`sys_write` then blasts the whole buffer to the terminal.

## What it does

| Step | Routine | Mechanism |
| --- | --- | --- |
| Clear screen | `ClearTerminal` | `sys_write` of `ESC[2J` + `ESC[01;01H` |
| Clear buffer | `ClrVid` | `REP STOSB` of 2025 spaces, then `LOOP` writes `LF` at the end of each 81-byte row |
| Ruler | `Ruler` | `LOOP` + `STOSB` over `RulerString`, starting at `1,1`, 32 characters |
| Chart | `main` | 7 rows × 32 characters from `AL=32`, `STOSB`, then `add rdi,COLS-CHRTLEN` to skip the rest of the row |
| Display | `Show` | `sys_write` of `COLS*ROWS` bytes |

Buffer addressing in `Ruler`: `Y-1` and `X-1` are folded into an offset by
`mov ah,COLS` / `mul ah`, which is an 8-bit multiply producing `AX = (Y-1)*81`,
then `add rdi,rax` / `add rdi,rbx`.

## The chart loops

```
mov rcx,224          ; characters 32..255
mov al,32
.DoLn:  mov bl,CHRTLEN    ; 32 per row
.DoChr: stosb
        jrcxz AllDone     ; after the 224th store
        inc al
        dec bl
        loopnz .DoChr     ; decrement RCX, repeat while BL != 0
        add rdi,COLS-CHRTLEN
        jmp .DoLn
```

`LOOPNZ` decrements `RCX` **and** tests `ZF` from the preceding `dec bl`, so one
instruction serves as both "next character" and "next row".

## Notes

* `STOSB` without `REP` is the chapter's point: a `REP`-prefixed store writes a
  contiguous run, while the chart needs 32 characters then a jump — the loop has
  to advance `RDI` itself.
* `ClrVid` must re-insert the `LF` after every row because the space fill
  overwrote the row ends; `dec rdi` before the loop makes the first `add
  rdi,COLS` land on the 81st byte.
* `COLS` is 81 (80 characters plus the `LF`), so the buffer is 2025 bytes and the
  screen looks right only for an 80-column terminal.
* `main` ends with `Exit: ret`, so the exit status is leftover `rax`.
* Nothing here uses the terminal's cursor addressing for the chart itself; only
  the initial clear sequence is a control code. The chart is ordinary text
  sprayed at the terminal in one write.

## Build and run

```bash
cmake --build build --target ch11_showchargcc
./build/bin/ch11_showchargcc/showchargcc
```

The terminal clears and fills with a ruler plus seven rows of characters 32–255.
Captured to a file, stdout is exactly 12 bytes of escape sequence followed by
2025 bytes of buffer.
