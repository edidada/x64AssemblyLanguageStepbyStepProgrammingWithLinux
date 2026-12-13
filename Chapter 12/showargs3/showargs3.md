# `showargs3.asm` — `printf` instead of `sys_write`s

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc showargs3.o -o showargs3 -no-pie` |
| CMake target | `ch12_showargs3` |
| Test case | `ch12-showargs3` |

The `showargs` idea done the C way: one `printf("Argument %d: %s")` per argument
in a loop that counts `argc` down. No `REPNE SCASB`, no length arithmetic, no newline
patching — and the argument strings are left untouched, because `printf` takes
its copy from the format string rather than from the data.

## What it does

```
main:
    push rbp / mov rbp,rsp      ; frame for the debugger only
    mov r14,rdi                 ; argc
    mov r13,rsi                 ; argv
    xor r12,r12                 ; argument index = 0
.showit:
    mov rdi,ArgMsg              ; "Argument %d: %s",10,0
    mov rsi,r12                 ; the index, for %d
    mov rdx,qword [r13+r12*8]   ; argv[index], for %s
    call printf
    inc r12
    dec r14                     ; count arguments down
    jnz .showit
    mov rsp,rbp / pop rbp / ret
```

With `showargs3 alpha beta` the three calls print the program name as argument
0, then `alpha` as 1, `beta` as 2.

## Notes

* `argc` is the loop counter and `r12` the index, so the walk stops when the
  count reaches zero. `r14` is destroyed by the countdown, which is fine
  because nothing else needs it.
* **No `xor rax,rax` before `printf`.** Variadic calls must set `AL` to the
  number of vector registers used (0 here); this listing skips it. It survives
  because glibc only acts on `AL` when it has to spill XMM registers, and no
  `double` is passed — but it is undefined behaviour by the ABI, and one
  stray SSE result in `rax` can send `printf` into its `movaps` path.
* The file's header comment claims the arguments are "addressed relative to
  `rbp`". They are not: the listing reads `argv` from `rsi` and indexes it with
  `r12`, and `rbp` only exists to give the debugger a frame. Chapter 11's
  `showargs2.asm` is the one that really walks `[rbp+8+rbx*8]`.
* `mov rsp,rbp` before `pop rbp` throws away anything pushed on the stack after
  the frame was built — here nothing, so it is just the symmetric teardown.
* `ret` hands control back to `__libc_start_main`, and the exit status is the
  last `printf` return value (the printed character count), not 0.
* `%s` never sees a length, so this is the one variant that cannot mangle
  `argv`; compare `showargs1gcc` and `showargs2`, which overwrite every
  argument's terminating NUL with `0Ah`.

## Build and run

```bash
cmake --build build --target ch12_showargs3
./build/bin/ch12_showargs3/showargs3 alpha beta
```

```
Argument 0: ./build/bin/ch12_showargs3/showargs3
Argument 1: alpha
Argument 2: beta
```
