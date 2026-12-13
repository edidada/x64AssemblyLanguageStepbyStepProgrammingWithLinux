# `answer.asm` — the first `printf` call

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc answer.o -o answer -no-pie` |
| CMake target | `ch12_answer` |
| Test case | `ch12-answer` |

The smallest possible libc program: one format string, three integer arguments,
one `call printf`. Everything the chapter is about — where arguments go, and why
`AL` matters — is visible in six lines.

## What it does

```
answermsg db "The answer is %d ... or is it %d? No! It's 0x%x!",10,0
answernum dd 42

main:
    mov rax,0            ; no vector registers are passed
    mov rdi,answermsg
    mov rsi,[answernum]  ; first %d
    mov rdx,43           ; second %d
    mov rcx,42           ; %x
    call printf
```

Output: `The answer is 42 ... or is it 43? No! It's 0x2a!`

## Argument mapping

| Register | Holds |
| --- | --- |
| `RDI` | format string |
| `RSI` | first variadic argument (`%d` → 42) |
| `RDX` | second (`%d` → 43) |
| `RCX` | third (`%x` → 2a) |
| `RAX` | number of **vector** registers used, must be 0 here |

`printf` is variadic, so the SysV ABI adds one rule: `AL` must say how many
SSE registers hold arguments. Passing 0 is mandatory whenever the call has no
`double`/`float` arguments; leave `RAX` holding junk and glibc's prolog writes
eight XMM registers into the register save area, which costs time and can crash
if the stack is not aligned.

## Notes

* `mov rsi,[answernum]` loads **eight** bytes from a four-byte `dd`. The extra
  half comes from the padding NASM emits after `answernum` in `.data`, which is
  zero, so `%d` sees 42. Loading `mov esi,[answernum]` would be tidier.
* `43` and `42` are immediates, not variables: the point is that the same
  value can be printed in decimal and in hex from the same call.
* The format string ends with `,0` — `printf` needs the NUL, unlike the
  `sys_write` calls earlier in the book which pass an explicit length.
* `main` ends with a plain `ret`, so the exit status is `rax` after `printf`
  (the number of characters printed, 49 in this case). Nothing sets a return
  value; the tests only require that the process is not killed by a signal.

## Build and run

```bash
cmake --build build --target ch12_answer
./build/bin/ch12_answer/answer
```

```
The answer is 42 ... or is it 43? No! It's 0x2a!
```
