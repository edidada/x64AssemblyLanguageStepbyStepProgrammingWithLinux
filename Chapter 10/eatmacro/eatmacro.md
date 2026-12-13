# `eatmacro.asm` — the console routines as macros

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `_start` |
| Link | freestanding: `ld -o eatmacro eatmacro.o` |
| CMake target | `ch10_eatmacro` |
| Test case | `ch10-eatmacro` |

Clears the terminal, centres an ad on row 12, parks the cursor at 1,23 and waits
for Enter — with the console handling written as `%macro` definitions so that
each call is expanded inline.

## The macros

| Macro | Arguments | Emits |
| --- | --- | --- |
| `ExitProg` | — | `mov rsp,rbp` / `pop rbp` / `sys_exit(60,0)` |
| `WaitEnter` | — | `sys_read(0, ...)` with whatever `RSI`/`RDX` are left |
| `WriteStr` | address, length | one `sys_write(1, ...)`, saving `R11`, `RAX`, `RCX` around it |
| `ClrScr` | — | `WriteStr ClearTerm,CLEARLEN` → `ESC[2J` |
| `GotoXY` | X, Y | pokes the two-digit X and Y into `PosTerm` and writes it |
| `WriteCtr` | row, address, length | `GotoXY` at `(80-len)/2`, then `WriteStr` |

`PosTerm` is `ESC "[01;01H"` — `ESC [ YY ; XX H`. `Digits` is a table of
two-character decimal pairs (`"000102…"`), so `mov cx,word [Digits+rdx*2]`
fetches both digits of a coordinate in one load and `mov word [PosTerm+2],cx`
drops them in place.

## What the program does

1. `ClrScr` — clear the screen.
2. `WriteCtr 12,AdMsg,ADLEN` — `(80 - 13) / 2 = 33`, so `ESC[12;33H` followed by
   `Eat At Joe's!`.
3. `GotoXY 1,23` — `ESC[23;01H`.
4. `WriteStr Prompt,PROMPTLEN` — `Press Enter: `.
5. `WaitEnter`, then `ExitProg`.

## Notes

* Every macro is a block of code, so `WriteStr`'s five bodies are expanded
  separately: once in `ClrScr`, twice inside `WriteCtr` (via `GotoXY` and its own
  call), once in the top-level `GotoXY`, and once for the prompt. The chapter's
  whole argument is "this is what you trade for zero call overhead".
* `WriteStr` preserves `RAX`/`RCX`/`R11` because `syscall` clobbers them;
  `ClrScr` and `GotoXY` preserve everything they touch, so nesting a macro
  three deep is safe.
* `WriteCtr` computes the column in `BL` and passes it to `GotoXY`, which pokes
  it into the **second** digit pair (`PosTerm+5`). The row goes to `PosTerm+2`.
* `WaitEnter` never sets `RSI`/`RDX`, so it inherits them from the preceding
  `WriteStr Prompt,PROMPTLEN`: `RSI` still points at `Prompt` in `.data` and
  `RDX` is still 13. `sys_read` therefore tries to write 13 bytes into a
  read-only page and returns `-EFAULT` instead of waiting. The program prints
  the prompt and exits immediately — which is why the test can assert the output
  without feeding any input.
* `_start` does `and rsp,-16` after establishing `RBP`, keeping the stack
  16-byte aligned even though nothing here calls libc.

## Build and run

```bash
cmake --build build --target ch10_eatmacro
./build/bin/ch10_eatmacro/eatmacro
```

On a terminal you see a cleared screen with `Eat At Joe's!` in the middle and a
prompt at the bottom left. Captured to a file the output is exactly:

```
ESC[2J ESC[12;33H "Eat At Joe's!" ESC[23;01H "Press Enter: "
```
