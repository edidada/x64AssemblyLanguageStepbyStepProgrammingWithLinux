# `eattermgcc.asm` — the same screen output, written with procedures

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `main` |
| Link | libc: `gcc eattermgcc.o -o eattermgcc -no-pie` |
| CMake target | `ch10_eattermgcc` |
| Test case | `ch10-eattermgcc` |

`eatmacro`'s output — clear the screen, centre `Eat At Joe's!` on row 12, prompt
at 1,23 — produced by four `call`ed routines instead of inline macro
expansions. Slightly smaller binary, one extra `call`/`ret` pair per use.

## The procedures

| Routine | In | Out |
| --- | --- | --- |
| `ClrScr` | — | `ESC[2J` to stdout |
| `GotoXY` | row in `AL`, column in `AH` | `ESC[YY;XXH` |
| `WriteCtr` | row in `AL`, text address in `RSI`, length in `RDX` | centres the text on that row |
| `WriteStr` | address in `RSI`, length in `RDX` | one `sys_write(1, ...)` |

`GotoXY` splits the packed coordinate the same way `eatmacro`'s macro does:
`mov bl,al` pokes the row digits into `PosTerm+2`, `mov bl,ah` pokes the column
digits into `PosTerm+5`, using the `Digits` two-digit table.

## What the program does

```
call ClrScr
xor  rax,rax / mov al,12 / mov rsi,AdMsg / mov rdx,ADLEN / call WriteCtr
mov  rax,0117h            ; AL = 23 (row), AH = 01 (column)
call GotoXY
mov  rsi,Prompt / mov rdx,PROMPTLEN / call WriteStr
mov  rax,0 / mov rdi,0 / syscall      ; wait for Enter
pop  rbp / ret
```

`0117h` is the memorable part: one 16-bit immediate carrying both coordinates,
with the low byte as the row because `GotoXY` expects row in `AL`.

## Notes

* `WriteCtr` computes `(80 - length) / 2` in `BL` with `sub bl,dl` — it relies on
  the length being ≤ 80 so the subtraction does not borrow. Pass an 81-character
  string and the column wraps to a garbage value.
* Each procedure saves only the registers it needs, unlike the macro version
  which the compiler-like expansion made free to clobber within its own block.
  `GotoXY` pushes `RAX, RBX, RCX, RDX, RSI` and pops them in reverse.
* The program ends with `pop rbp` + `ret`, so the exit status is the return value
  of the final `sys_read` — 60 or so in practice, not 0. The tests only require
  that it was not killed by a signal.
* Output is byte-identical to `eatmacro`'s: both centre a 13-character message
  with the same integer division.

## Build and run

```bash
cmake --build build --target ch10_eattermgcc
./build/bin/ch10_eattermgcc/eattermgcc
```

Captured output:

```
ESC[2J ESC[12;33H "Eat At Joe's!" ESC[23;01H "Press Enter: "
```
