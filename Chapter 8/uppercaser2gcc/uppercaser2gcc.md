# `uppercaser2gcc.asm` — block I/O, one syscall per 128 bytes

| | |
| --- | --- |
| Chapter | 8 |
| Entry point | `main` |
| Link | libc: `gcc uppercaser2gcc.o -o uppercaser2gcc -no-pie` |
| CMake target | `ch08_uppercaser2gcc` |
| Test case | `ch08-uppercaser2gcc` |

The same filter as `uppercaser1gcc` — lower case to upper case on stdin →
stdout — but reading and writing 128-byte blocks, so the number of kernel calls
drops by two orders of magnitude.

## What it does

1. `Read`: one `sys_read` of up to `BUFFLEN` (128) bytes into `Buff`.
2. `mov r12,rax` saves the byte count for the later write; `cmp rax,0` / `je Done`
   detects end of file.
3. The scan walks the buffer **downwards**:
   `mov rbx,rax` (count) and `mov r13,Buff` / `dec r13`, so `[r13+rbx]` addresses
   byte `count-1`, then `dec rbx` moves to `count-2` … down to `0`.
4. Each byte gets the same `61h` / `7Ah` range test as in `uppercaser1gcc`,
   with local labels `.Next`.
5. `Write`: one `sys_write` of `r12` bytes, then `jmp Read` for the next block.

## Notes

* The `r13 = Buff - 1` trick exists so a single indexed operand can address the
  block without a second base register; the alternative would be
  `cmp byte [Buff+rbx-1],61h`, which does not encode in one instruction.
* `R12` and `R13` are callee-saved under the SysV ABI and the code never
  restores them. Nothing calls back into libc afterwards, so it is harmless
  here — but it is the kind of thing that breaks when the same block is pasted
  into a function that returns.
* The last block can be short: `r12` holds the real count from `sys_read`, and
  the write uses that, not `BUFFLEN`.
* `Done:` is a bare `ret`. `main` therefore returns to glibc with `rax` set to
  the 0 that ended the loop's `sys_read`, so the exit status is 0 here — one of
  the few `ret`-ending programs in the book that gets that right by accident.
* `testfile.txt` is the book's larger sample input.

## Build and run

```bash
cmake --build build --target ch08_uppercaser2gcc
./build/bin/ch08_uppercaser2gcc/uppercaser2gcc < testfile.txt > upper.txt
```

or with a fixed string:

```bash
printf 'The Quick Brown Fox\r\n0123 abc xyz\n' \
  | ./build/bin/ch08_uppercaser2gcc/uppercaser2gcc
```

```
THE QUICK BROWN FOX
0123 ABC XYZ
```
