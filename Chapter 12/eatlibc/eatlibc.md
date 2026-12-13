# `eatlibc.asm` — `puts`, and why the output disappears

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc eatlibc.o -o eatlibc -no-pie` |
| CMake target | `ch12_eatlibc` |
| Test case | `ch12-eatlibc` |

One libc call: `puts("Eat at Joe's!")`. The interesting part is what happens
afterwards — the program exits through `sys_exit` instead of returning, so libc
never gets to flush its buffer.

## What it does

```
EatMsg: db "Eat at Joe's!",0

main:
    push rbp / mov rbp,rsp
    mov rdi,EatMsg
    call puts            ; prints the string plus a newline
    xor rax,rax
    mov rsp,rbp / pop rbp
    mov rax,60 / mov rdi,0 / syscall
```

## Notes

* `puts` appends a newline itself, so the message needs no `10` in the data —
  unlike `sys_write`, which writes exactly the bytes it is given.
* **The output only appears if stdout is a terminal.** When stdout is a pipe or a
  file, libc buffers it (fully buffered, not line buffered) and the `sys_exit`
  bypasses `exit()`, which is what would have flushed the buffer. The bytes are
  lost. The test therefore runs this program as `stdbuf -o0 ./eatlibc`.
* This is the practical demonstration of Chapter 6's `sys_exit` trick being
  dangerous: it is safe only while the program writes with `sys_write`.
* `xor rax,rax` sets up a 0 return value that never gets used, because the
  program exits through the kernel instead of `ret`ging into `__libc_start_main`.
* `main` still builds and tears down a frame (`push rbp` … `pop rbp`) so a
  debugger can unwind before the final `syscall`.

## Build and run

```bash
cmake --build build --target ch12_eatlibc
./build/bin/ch12_eatlibc/eatlibc          # prints on a terminal
stdbuf -o0 ./build/bin/ch12_eatlibc/eatlibc | cat   # forces a flush
```

```
Eat at Joe's!
```
