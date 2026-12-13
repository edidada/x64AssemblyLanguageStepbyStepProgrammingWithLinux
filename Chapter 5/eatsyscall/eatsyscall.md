# `eatsyscall.asm` — the book's first `_start` program

| | |
| --- | --- |
| Chapter | 5 |
| Entry point | `_start` |
| Link | freestanding: `ld -o eatsyscall eatsyscall.o`, here `gcc -nostdlib -static -no-pie` |
| CMake target | `ch05_eatsyscall` |
| Test case | `ch05-eatsyscall` |

The canonical first program: an ELF executable with no C runtime at all. The
kernel starts the process at `_start`, the code writes one line and exits.

## What it does

1. `.data` holds `EatMsg: db "Eat at Joe's!",10`; the `10` is the line feed
   that turns the message into a proper line.
2. `EatLen: equ $-EatMsg` — the assembler computes the length from the two
   addresses, so adding characters to the message never breaks the write.
3. `sys_write(1, EatMsg, EatLen)` prints the message.
4. `sys_exit(0)` terminates the process.

`push rbp` / `mov rbp,rsp` at the top is only there so that `gdb` can walk the
stack; there is no caller and no `pop`.

## Notes

* `global _start` is what makes `ld` look here for the entry point. Without it
  the link fails with "cannot find entry symbol _start".
* The header comment tells you to assemble with `-F stabs`. That format no
  longer exists in modern NASM (2.x removed STABS output); the build here uses
  `-g -F dwarf`, which is what the book's own makefile also settled on.
* Being static and freestanding, the binary is roughly 9 KB with nothing in it
  but the message and two `syscall` instructions — no `crt1.o`, no libc.
* `.bss` is declared but empty: it is there to show the three-section layout,
  not because anything lives in it.

## Build and run

```bash
cmake --build build --target ch05_eatsyscall
./build/bin/ch05_eatsyscall/eatsyscall
```

Output:

```
Eat at Joe's!
```

Exit status 0, because the program leaves through `sys_exit` rather than
returning into a runtime.
