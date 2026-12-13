# `showargs1gcc.asm` — walking `argv` from `main`

| | |
| --- | --- |
| Chapter | 11 |
| Entry point | `main` |
| Link | libc: `gcc showargs1gcc.o -o showargs1gcc -no-pie` |
| CMake target | `ch11_showargs1gcc` |
| Test case | `ch11-showargs1gcc` |

Prints every command-line argument on its own line, finding the end of each
string with `REPNE SCASB` and computing the length from the pointers. The
arguments arrive from the C runtime, so no stack arithmetic is needed.

## What it does

1. `mov r14,rsi` / `mov r15,rdi` — `argv` table and `argc` from `main`'s
   arguments.
2. `cmp qword r15,MAXARGS` / `ja Error` — reject more than five arguments.
3. For each `rbx` in `0..argc-1`:
   * `rdi = [r14+rbx*8]` — address of the string; `rdx = rdi` keeps a copy.
   * `rcx = 0FFFFh`, `cld`, `repne scasb` — scan for the terminating `0`.
   * `jnz Error` — no terminator within 65535 bytes is an error.
   * `mov byte [rdi-1],10` — overwrite the `0` with a line feed, so the string
     becomes printable as-is.
   * `sub rdi,rdx` — the length is `end - start`, which includes the newline.
   * `sys_write(1, rdx, r13)` — print it.
4. `ret` when the counter reaches `argc`.

## Notes

* `argc` and `argv` come in `RDI`/`RSI` because this is `main` under the SysV
  ABI. Chapter 12's `showargs3` does the same job with `printf`.
* The strings are **modified in place**: the terminating NUL of each argument
  becomes `0Ah`. That is safe (they live in the writable stack area) but
  destructive — anything later in the same process sees `argv` with embedded
  newlines.
* The error branch is mislabelled and miswired. Its comments say "Specify
  sys_write call" / "File Descriptor 2: Standard Error", but the code passes
  `rax = 1`, `rdi = 1` — that is descriptor **1**, stdout. The error message
  lands on stdout, mixed into the normal argument stream.
* `MAXARGS` is 5: `showargs1gcc test` counts the program name, so at most four
  real arguments get through.
* `Exit: ret` — `main` returns with `rax` holding the last `sys_write` result,
  so the exit status is a small leftover number (4 in practice), not 0.
* `mov rcx,0000ffffh` is the scan budget: 65535 bytes is far more than any
  argument, but it is the only thing standing between `repne scasb` and a
  runaway search if an argument were malformed. `RAX` must be 0 before the
  scan (`xor rax,rax`), otherwise `scasb` chases the wrong byte.

## Build and run

```bash
cmake --build build --target ch11_showargs1gcc
./build/bin/ch11_showargs1gcc/showargs1gcc one two
```

```
./build/bin/ch11_showargs1gcc/showargs1gcc
one
two
```
