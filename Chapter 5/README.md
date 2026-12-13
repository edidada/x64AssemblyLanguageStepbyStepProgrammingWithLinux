# Chapter 5 — First steps: `sys_write` and `sys_exit`

The narrowest possible x86-64 Linux program: put a message address in `RSI`, a
length in `RDX`, call `sys_write`, then hand the kernel `sys_exit`. No C
library, no startup code, no `main` — the linker entry point is `_start`.

## Programs

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| [`eatsyscall/eat1.asm`](eatsyscall/eat1.md) | The same idea but exporting `main`, i.e. built the way an IDE such as SASM expects, and exiting straight through `sys_exit` | `ch05_eat1` | `ch05-eat1` |
| [`eatsyscall/eatsyscall.asm`](eatsyscall/eatsyscall.md) | The book's first program: `_start`, `sys_write(1, EatMsg, EatLen)`, `sys_exit(0)` | `ch05_eatsyscall` | `ch05-eatsyscall` |

`eat1.asm` writes exactly 13 bytes (`Eat at Joe's!`) with no trailing newline;
`eatsyscall.asm` builds the length with `EatLen equ $-EatMsg`, so the `10` in
the message becomes the newline and the length is computed by NASM.

## Other files

| File | Purpose |
| --- | --- |
| `eatsyscall/makefile` | The original `nasm` + `ld` lines the book prints |
| `eatsyscall/YASMmakefile` | The same build with YASM instead of NASM |
| `samlinux.txt`, `samwindows.txt` | The 15-byte "Sam was a man." sample used as a dump/read input elsewhere in the book |

## Reading the assembly

* `SECTION .data` holds the initialised message; `SECTION .bss` is empty and
  only declared to show where uninitialised data would live.
* `global _start` is what `ld` needs; without it the link fails with
  "cannot find entry symbol _start".
* Both programs jump straight to the kernel, so there is nothing to flush and
  nothing to return to: the exit status is whatever `RDI` holds at the final
  `syscall`.

## Building just this chapter

```bash
cmake --build build --target ch05_eat1 ch05_eatsyscall
ctest --test-dir build -R ch05 --output-on-failure
```
