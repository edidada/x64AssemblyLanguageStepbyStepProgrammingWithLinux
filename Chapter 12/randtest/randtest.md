# `randtest.asm` — `rand`, seven ways to slice it

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc randtest.o -o randtest -no-pie` |
| CMake target | `ch12_randtest` |
| Test case | `ch12-randtest` |

Seeds `rand` from the clock, then pulls 36 values in seven different widths by
calling one of seven entry points through a register — the chapter's
demonstration of function pointers — and finishes by building a 70-character
random string from a 64-character table.

## The seven entry points

`rand()` returns 31 random bits (0 … 2^31-1 in glibc's `RAND_MAX`). Anything
narrower is produced by shifting the result right, keeping the high bits, which
are the "most random" ones:

| Entry | Shift | Range |
| --- | --- | --- |
| `pull31` | 0 | 0 – 2 147 483 647 |
| `pull20` | 11 | 0 – 1 048 575 |
| `pull16` | 15 | 0 – 65 535 |
| `pull8` | 23 | 0 – 255 |
| `pull7` | 24 | 0 – 127 |
| `pull6` | 25 | 0 – 63 |
| `pull4` | 27 | 0 – 15 |

All seven `jmp` into a shared `pull` block that saves `RCX` (which `rand`
destroys), shifts by `CL`, and returns in `RAX`.

## The three helpers

| Routine | Job |
| --- | --- |
| `puller` | calls the address in `R13` `[Pulls]` (36) times, filling `Stash` |
| `shownums` | prints 6 per row, passing the 6th on the stack |
| `Bufclr` | zeroes the 75-byte character buffer |

`puller` is why `R13` matters: the six-size selection is done at run time by
loading a different label address into `R13`, not by choosing a different call
instruction.

## Notes

* `shownums` is the only variadic call in the book that needs more than six
  register arguments: `printf("%10d %10d %10d %10d %10d %10d", …)` takes the
  sixth on the stack via `push qword [Stash+r13*8+40]`, then cleans up with
  `add rsp,8`.
* `Display` really does print `numbners` — a typo in the book's listing, kept
  verbatim here and asserted by the test.
* The first label also says **32-bit** even though `pull31` returns 31 bits;
  `main` passes `rdx = 32` for that block and then 20/16/8/7/6/4 for the rest.
  Both the typo and the off-by-one label are part of the golden output.
* This program carries its own copy of the seven `pull` stubs instead of
  linking `Chapter 12/textfile/linlib.asm`; the two copies are identical
  except that `linlib` also exports `seedit` and `newline`.
* `CharTbl` is 64 characters (`0-9`, `A-Z`, `a-z`, `-`, `@`), which is exactly
  the range of `pull6`; indexing it with `[CharTbl+rax]` needs no modulo.
* The character buffer is filled **backwards** (`dec rbx` first), then printed
  with `puts`, so the string is in the right order once the fill finishes.
* `NewLine` is a single `db 0`, used as a "print an empty line" trick with
  `puts`.
* `[Pulls]` is a `dq 36` in `.data` but read as a memory operand, so the count
  can be changed without recompiling the loops.
* Ends with `ret`; exit status is leftover `rax` (1 in practice).

## Build and run

```bash
cmake --build build --target ch12_randtest
./build/bin/ch12_randtest/randtest
```

Seven labelled blocks of six rows of six numbers, then a 70-character random
string between blank lines. Because the seed is `time(NULL)`, the numbers differ
every run — the test only checks the labels, the row shape and the string
length.
