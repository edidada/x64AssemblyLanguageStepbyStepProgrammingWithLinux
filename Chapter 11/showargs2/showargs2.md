# `showargs2.asm` — reading `argc`/`argv` off the stack

| | |
| --- | --- |
| Chapter | 11 |
| Entry point | `_start` |
| Link | freestanding: `ld -o showargs2 -g showargs2.o` |
| CMake target | `ch11_showargs2` |
| Test case | `ch11-showargs2` |

The same "print every argument" job without libc, so the arguments have to be
dug out of the initial stack by hand: `argc` at `[rbp+8]`, the `argv` pointers
from `[rbp+16]` upward. Lengths are computed first and stashed in a table, then
everything is printed in a second pass.

## What it does

```
_start:
    push rbp
    mov  rbp,rsp
    and  rsp,-16
    mov  r13,[rbp+8]        ; argc
    cmp  qword r13,MAXARGS  ; 10
    ja   Error
    mov  rbx,1              ; stack offset index starts at 1
ScanOne:
    mov  rdi,[rbp+8+rbx*8]  ; address of argument rbx
    mov  rcx,0000FFh
    cld
    repne scasb             ; find the terminating 0
    jnz  Error
    mov  byte [rdi-1],10    ; replace the 0 with LF
    sub  rdi,rdx            ; length = end - start
    mov  [ArgLens+rbx*8],rdi
    inc  rbx
    cmp  rbx,r13
    jbe  ScanOne
Showem:
    sys_write(1, [rbp+8+rbx*8], [ArgLens+rbx*8])
    ...loop...
    sys_exit(60,0)
```

`rbx` starts at **1** rather than 0 because `[rbp+8]` is `argc`: slot 0 of the
argv area is `[rbp+8+8]`, i.e. `rbx = 1`.

## The stack layout it relies on

```
rbp+8      argc
rbp+16     argv[0]
rbp+24     argv[1]
...
```

This is the Linux process start-up stack, which the kernel builds before jumping
to `_start`; `argc` and `argv` are the first two words after the return address
that `push rbp` has just preserved.

## Notes

* `MAXARGS` is 10 and `ArgLens: resq MAXARGS` lives in `.bss`, so a table of ten
  64-bit lengths is reserved up front.
* The scan limit is `0000FFh` (255) here, while the comment claims 65535 — the
  value was tightened in a later revision of the listing. Either way it is a
  guard against running off the end of a broken argument.
* Arguments are again modified in place: the NUL becomes `0Ah`.
* Two passes are used instead of printing inside the scan loop because `scasb`
  leaves `RDI` past the terminator; a table of lengths is simpler than
  re-deriving addresses.
* `_and rsp,-16` after establishing `RBP` keeps the stack aligned even though
  nothing calls libc.
* Ends with `sys_exit(60,0)`, so the exit status really is 0 — the one
  `showargs` variant that gets it right.

## Build and run

```bash
cmake --build build --target ch11_showargs2
./build/bin/ch11_showargs2/showargs2 one two
```

```
./build/bin/ch11_showargs2/showargs2
one
two
```
