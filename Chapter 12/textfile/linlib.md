# `linlib.asm` — the assembly library behind `textfile`

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | none — a library of exported procedures |
| Link | object only; `textfile.asm` brings it in with `extern seedit` / `extern pull6` |
| CMake target | `ch12_textfile` (compiled together with `textfile.asm`) |
| Test case | none of its own — exercised through `ch12-textfile-random` |

Two jobs: seed `rand` from the clock, and hand out pseudo-random numbers of
seven different widths from one shared body. A third procedure, `newline`,
prints N line feeds by pointing `printf` into the middle of a pre-built block
of them.

## The `pull` family

`rand()` yields 31 bits; the **high** bits are the random ones, so every narrower
result is `rand() >> (31 - width)`:

| Export | Shift in `CL` | Range |
| --- | --- | --- |
| `pull31` | 0 | 0 – 2 147 483 647 |
| `pull20` | 11 | 0 – 1 048 575 |
| `pull16` | 15 | 0 – 65 535 |
| `pull8` | 23 | 0 – 255 |
| `pull7` | 24 | 0 – 127 |
| `pull6` | 25 | 0 – 63 |
| `pull4` | 27 | 0 – 15 |

Each stub only loads `CL` and jumps:

```
pull6:  mov rcx,25
        jmp pull
pull:   push rcx        ; rand clobbers RCX
        call rand
        pop rcx
        shr rax,cl
        ret
```

## `seedit` and `newline`

| Procedure | Mechanism |
| --- | --- |
| `seedit` | `time(NULL)` → `srand(that)`. `xor rdi,rdi` passes the null pointer that makes `time` read the clock. |
| `newline` | `RCX = 10 - RAX`, then `add RCX, nl` and pass that address to `printf`; the `0` that ends `nl` stops the output at the right count. |

`newline` is pointer arithmetic instead of a loop: `nl` holds ten `10` bytes and
a terminating `0`, and starting `printf` at offset `10 - n` prints exactly `n`
line feeds. Legal input is 1–10; 0 prints nothing.

## Notes

* Only `seedit` and `pull6` are actually consumed by `textfile.asm`. `pull20`,
  `pull16`, `pull8`, `pull7`, `pull4`, and `newline` are exported for
  completeness — `newline` is used in the book's `randtest` discussion but not
  in this chapter's program, which builds its own `NewLine` string.
* `LineBase db 'Number is: %d',10,0` is a leftover from the chapter's earlier
  drafts; nothing references it.
* `pull4` really is "marginal": four bits out of thirty-one is 1/2^27 of the
  seed space, so the sequence repeats noticeably quickly.
* The header comment promises that `pull` respects `RBP`, `RSI`, `RDI` and `RBX`.
  It only saves `RCX` explicitly — the others survive because neither `rand`
  nor the compute touches them. `call rand` does clobber the caller-saved
  registers (`RAX`, `RCX`, `RDX`, `RSI`, `RDI`, `R8`–`R11`), so a caller that
  needs its `RSI`/`RDI` across a `pull6` must save them itself.
* `newline` never clears `AL` before `printf`, so it violates the variadic
  convention that says how many vector registers are in use; funnily, `RAX`
  still holds the caller's newline count. Fix would be `xor rax,rax` right
  before the `call`.
* `srand` is called once, at the top of `textfile`'s `main`, so every run of the
  program produces a different random line — the test asserts shape, not values.

## Assemble

```bash
nasm -f elf64 -g -F dwarf linlib.asm
```

Or, through CMake, as part of the `textfile` target:

```bash
cmake --build build --target ch12_textfile
```
