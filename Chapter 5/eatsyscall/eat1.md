# `eat1.asm` — first attempt, entered at `main`

| | |
| --- | --- |
| Chapter | 5 |
| Entry point | `main` |
| Link | libc (`gcc`), although it never calls into it |
| CMake target | `ch05_eat1` |
| Test case | `ch05-eat1` |

The very first program in the book: write a fixed string with `sys_write`, then
leave with `sys_exit`. Nothing else — no C runtime work, no return value.

## What it does

1. `mov rax,1` / `rdi,1` / `rsi, eatmsg` / `rdx, 13` — `sys_write` to standard
   output, thirteen bytes, `Eat at Joe's!` with no trailing newline.
2. `mov rax,60` / `rdi,0` / `syscall(60, 0)` — `sys_exit` with status 0.

`eatmsg` is defined with a terminator (`db "Eat at Joe's!", 0`), but the length
is hard-coded as 13, so the `0` is never written. That is deliberate: it shows
what a length argument means before Chapter 5 introduces `equ $-`.

## Notes

* The commented-out `%include "io64.inc"` at the top is SASM's macro include;
  it is only needed when the program calls libc functions, which this one does
  not.
* `main` is declared `global` but the body is the same as `_start`'s would be.
  The only reason for `main` is that this file is built inside an IDE that links
  a normal C program.
* There is no `push rbp` / `pop rbp` pair — `mov rbp,rsp` exists only so a
  debugger has a frame pointer. Since the process dies in the kernel on the
  second `syscall`, nothing ever unwinds that frame.
* Because it exits through `sys_exit`, the program's exit status is exactly 0,
  unlike the glibc `main` programs later in the book that `ret`.

## Build and run

```bash
cmake --build build --target ch05_eat1
./build/bin/ch05_eat1/eat1
```

Output: `Eat at Joe's!` followed by the shell prompt on the same line, because
no newline is printed.
