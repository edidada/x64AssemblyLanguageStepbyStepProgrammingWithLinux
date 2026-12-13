# `uppercaser1gcc.asm` — one character at a time

| | |
| --- | --- |
| Chapter | 8 |
| Entry point | `main` |
| Link | libc: `gcc uppercaser1gcc.o -o uppercaser1gcc -no-pie` |
| CMake target | `ch08_uppercaser1gcc` |
| Test case | `ch08-uppercaser1gcc` |

A filter: read one byte from standard input, convert `a`–`z` to upper case, write
that byte to standard output, repeat until end of file. One `sys_read` and one
`sys_write` **per character**, which is exactly the inefficiency
`uppercaser2gcc` is written to fix.

## What it does

| Step | Code |
| --- | --- |
| Read | `rax=0, rdi=0, rsi=Buff, rdx=1` then `syscall` |
| EOF test | `cmp rax,0` / `je Exit` — a return value of 0 means end of file |
| Range test | `cmp byte [Buff],61h` / `jb Write` and `cmp byte [Buff],7Ah` / `ja Write` |
| Convert | `sub byte [Buff],20h` |
| Write | `rax=1, rdi=1, rsi=Buff, rdx=1` then `syscall`, then `jmp Read` |

Note that nothing is ever written for a byte that fails the range test *before*
the conversion — but the `Write` label is shared: out-of-range characters fall
through to it unchanged, and converted characters arrive there by falling off
the end of the `sub`.

## Notes

* Only the low byte of the buffer is examined, so the upper-case test is also a
  test that the character is ASCII: `61h`–`7Ah` covers nothing else.
* `Exit:` is a plain `ret`, so `main` returns to glibc with whatever `rax` held.
  The three lines after it (`mov rax,60` / `mov rdi,0` / `syscall`) are dead
  code left over from an earlier version that exited through the kernel; only
  the first of the three is outside the label, the other two are commented out.
* Digits, punctuation, `CR` and `LF` pass through untouched, which is what makes
  the program usable as a Unix filter in a pipeline:
  `./uppercaser1gcc < input.txt > output.txt`.
* The seven-byte `gazabo.txt` next to the listing is the book's sample input.

## Build and run

```bash
cmake --build build --target ch08_uppercaser1gcc
printf 'Hello, World!\n9z\n' | ./build/bin/ch08_uppercaser1gcc/uppercaser1gcc
```

Output:

```
HELLO, WORLD!
9Z
```
