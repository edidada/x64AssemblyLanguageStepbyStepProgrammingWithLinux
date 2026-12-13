# `eatsyscallgcc.asm` — the same program, entered at `main`

| | |
| --- | --- |
| Chapter | 6 |
| Entry point | `main` |
| Link | libc: `gcc eatsyscallgcc.o -o eatsyscallgcc` |
| CMake target | `ch06_eatsyscallgcc` |
| Test case | `ch06-eatsyscallgcc` |

Chapter 5's program rebuilt so that a C toolchain can link it: the entry point
becomes `main`, `gcc` supplies the ELF startup code, and the code still talks
to the kernel directly instead of returning to libc.

## What it does

1. `global main` replaces `global _start`.
2. `sys_write(1, EatMsg, EatLen)` prints `Eat at Joe's!` and a newline.
3. `sys_exit(0)` ends the process without ever returning to the C runtime.

## Notes

* The prolog is written in the unusual order `mov rbp,rsp` **then** `push rbp`.
  Setting `rbp` before the push means `rbp` points at the return address and
  the saved value sits one slot below it; the matching `pop rbp` before
  `sys_exit` restores the caller's `rbp` from that slot, so the pair is
  consistent and harmless. It is the listing's quirk, not a bug worth fixing.
* Because `gcc` links it, the SysV ABI applies to anything that runs before
  `main`: `argc` will be in `RDI`, `argv` in `RSI`, and the stack arrives
  16-byte aligned. The program ignores all three.
* Saying `sys_exit` instead of `ret` is legal and is the whole point of the
  chapter: the runtime is never given a chance to flush stdio, run `atexit`
  handlers or destroy TLS. For a program that only used `sys_write` this changes
  nothing; for `eatlibc` in Chapter 12 it makes output disappear.
* The source still carries the length in `EatLen equ $-EatMsg`, so the same
  message table works in both chapters.

## Build and run

```bash
cmake --build build --target ch06_eatsyscallgcc
./build/bin/ch06_eatsyscallgcc/eatsyscallgcc
```

Output is byte-identical to `Chapter 5/eatsyscall/eatsyscall`: one line,
`Eat at Joe's!`. The binary is much larger, because the C startup code and
libc are now linked in.
