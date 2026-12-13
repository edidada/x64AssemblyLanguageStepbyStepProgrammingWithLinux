# `kangaroo.asm` — patching `.data` in place

| | |
| --- | --- |
| Chapter | 7 |
| Entry point | `main` |
| Link | none — assembled as an object and stepped through in `gdb` |
| CMake target | `ch07_kangaroo` |
| Test case | none (assemble only) |

A sandbox for `gdb`: eight characters of `.data` are converted from upper case
to lower case by writing back into the very bytes that hold the string. Nothing
is printed, and the program has no exit path.

## What it does

```
section .data
    Snippet db "KANGAROO"
section .text
    global main
main:
    mov rbp,rsp        ; frame pointer for the debugger
    nop
    mov rbx,Snippet    ; address of the first character
    mov rax,8          ; eight characters to convert
DoMore:
    add byte [rbx],32  ; 'A'(41h) + 20h = 'a'(61h)
    inc rbx
    dec rax
    jnz DoMore
    nop
```

`add byte [rbx],32` is the reverse of the uppercaser's `sub byte [...],20h`, and
it operates directly on the read/write data segment: there is no second buffer.

## Notes

* This is the first place the book demonstrates that `.data` is **writable** at
  run time. `Snippet` sits in the ELF's data segment, which is mapped writable;
  doing the same to a `.rodata` string would fault.
* The absolute address `mov rbx,Snippet` only assembles into a fixed-address
  move when the binary is non-PIE. That is one reason `-no-pie` appears all over
  the book's build lines.
* The listing ends after the second `nop` with no `ret`: execution would run off
  the end of `main`. In the debugger you stop at the second `nop` and inspect
  `Snippet`. The test suite therefore only assembles this file.
* Watch `Snippet` in the data window: after the loop it reads `kangaroo`.

## Build

```bash
cmake --build build --target ch07_kangaroo
```

The object lands next to the other Chapter 7 objects; there is no executable to
run.
