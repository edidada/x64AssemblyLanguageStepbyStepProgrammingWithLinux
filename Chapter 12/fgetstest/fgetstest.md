# `fgetstest.asm` — `fgets` into a buffer sized by its own length

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc fgetstest.o -o fgetstest -no-pie` |
| CMake target | `ch12_fgetstest` |
| Test case | `ch12-fgetstest` |

A single `fgets` limited to the size of a 20-byte buffer, then `printf` of the
result. Shows how the `$-testbuf` idiom supplies the length argument, and what
`fgets` does when the line is longer than the buffer.

## What it does

```
message:  db "You just entered: %s."
testbuf:  resb 20
BUFLEN    equ $-testbuf          ; 20

    mov rdi,testbuf
    mov rsi,BUFLEN
    mov rdx,[stdin]
    call fgets

    mov rdi,message
    mov rsi,testbuf
    xor rax,rax                  ; no vector arguments
    call printf
```

## Notes

* `fgets(buf, n, stream)` reads at most `n-1` characters and always NUL-terminates,
  so a 20-byte buffer can hold 19 characters. If the input line is longer, the
  rest stays in the stream for the next read.
* `$-testbuf` works because `testbuf` is the last thing in `.bss`; the location
  counter at that point is the end of the reservation, so the difference is the
  size. Put another `resb` after it and `BUFLEN` silently changes.
* `message` deliberately has **no** `10` in it: the newline the user typed is
  inside the buffer and is printed by `%s`, so the output reads
  `You just entered: hi` then `.` on the next line.
* `and rsp,-16` after `mov rbp,rsp` is a no-op here: the `call` that entered
  `main` left `RSP % 16 == 8`, and `push rbp` already took it to 0, which is the
  alignment `printf` wants. It is kept because the book writes every libc
  routine this way; it would matter only if something were pushed between here
  and the call.
* `%s` needs no `AL` value, but `xor rax,rax` is still required by the variadic
  ABI; it is written out here as the habit the chapter teaches.
* Ends with `ret`; the exit status is whatever `printf` returned (the printed
  character count), not 0.

## Build and run

```bash
cmake --build build --target ch12_fgetstest
printf 'hi\n' | ./build/bin/ch12_fgetstest/fgetstest
```

```
You just entered: hi
.
```
