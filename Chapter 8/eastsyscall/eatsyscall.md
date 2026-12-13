# `eatsyscall.asm` (Chapter 8) — the starting point again

| | |
| --- | --- |
| Chapter | 8 |
| Entry point | `_start` |
| Link | freestanding: `ld -o eatsyscall eatsyscall.o` |
| CMake target | `ch08_eastsyscall` |
| Test case | `ch08-eastsyscall` |

A byte-for-byte repeat of the Chapter 5 program, included because Chapter 8
starts by re-reading it: the chapter is about *where the bytes go* — descriptors
0, 1, 2 — and this program is the smallest example of "descriptor 1 is stdout".

## What it does

Same as [`Chapter 5/eatsyscall/eatsyscall.asm`](../../Chapter%205/eatsyscall/eatsyscall.md):

1. `sys_write` with `rax=1`, `rdi=1` (stdout), `rsi=EatMsg`, `rdx=EatLen`.
2. `sys_exit(60)` with status 0.

## Notes

* The only editing difference from the Chapter 5 copy is the directory name, so
  the two targets are distinguished by CMake target name
  (`ch05_eatsyscall` vs `ch08_eastsyscall`) and land in separate
  `build/bin/` subdirectories while keeping the original file name.
* Everything the chapter then adds revolves around the `rdi` argument:
  descriptor 1 for stdout, 0 for stdin (`uppercaser1gcc`), 2 for stderr
  (`xlat1gcc` writes its status lines there).
* The header comment still mentions `-F stabs`; the build uses `-g -F dwarf`.

## Build and run

```bash
cmake --build build --target ch08_eastsyscall
./build/bin/ch08_eastsyscall/eatsyscall
```

Output: `Eat at Joe's!` on one line.
