# Chapter 6 — Linking with `gcc`, calling it `main`

Chapter 5's program again, but built the way a C toolchain expects: the entry
point is `main`, `gcc` supplies the ELF startup code and the C runtime, and the
program still writes with `sys_write` and leaves with `sys_exit` rather than
`return`.

## Program

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| [`eatsyscallgcc/eatsyscallgcc.asm`](eatsyscallgcc/eatsyscallgcc.md) | `global main` instead of `_start`; a stack frame (`push rbp` / `mov rbp,rsp`) so a debugger can unwind; the same `sys_write` + `sys_exit` pair | `ch06_eatsyscallgcc` | `ch06-eatsyscallgcc` |

## Why the difference matters

* `ld -o eatsyscall eatsyscall.o` links a bare `_start` object. `gcc -o
  eatsyscallgcc eatsyscallgcc.o` adds `crt1.o`, `crti.o`, `crtn.o` and pulls in
  libc, which is what an IDE's "build and run" button does.
* Because the runtime calls `main`, the SysV ABI applies: `argc` arrives in
  `RDI`, `argv` in `RSI`, and the stack must be 16-byte aligned at every call
  site — the reason the book's later chapters fuss over stack pointer alignment.
* The program itself never returns to the runtime: it issues `sys_exit(0)`
  directly. That is legal, and it is also why nothing buffered is ever flushed
  (compare `Chapter 12/eatlibc`).
