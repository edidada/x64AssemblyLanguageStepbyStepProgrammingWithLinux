# `newsandbox.asm` — an empty sandbox

| | |
| --- | --- |
| Chapter | 7 |
| Entry point | `main` |
| Link | none — nothing to run |
| CMake target | `ch07_newsandbox` |
| Test case | none (assemble only) |

The smallest useful file in the book: an empty `main` with two `nop` markers and
the three-section skeleton, ready to be filled in with whatever experiment you
want to single-step.

## What it does

```
section .data
section .text
    global main
main:
    nop            ; stop here
    ; put your experiments between the two nops
    nop
section .bss
```

Nothing at all. The two `nop`s are documentation: "put your experiments
between the two nops" is the pattern used throughout Chapters 7 to 11.

## Notes

* Both `SECTION .data` and `SECTION .bss` are declared empty. NASM is happy
  with a section directive that is followed immediately by the next one.
* `.bss` is written *after* `.text` here. Section order in the source does not
  have to match memory order; NASM sorts and merges by name when it writes the
  object file.
* Because there is no `ret` and no `sys_exit`, running the binary walks off the
  end of `main` into whatever bytes the linker placed next. Consider it a
  template, not a program, and keep it in the debugger.
* `gdb` needs the frame pointer to unwind cleanly, so uncommented the body
  usually starts with `mov rbp,rsp` — the commented-out line in this file shows
  exactly that.

## Build

```bash
cmake --build build --target ch07_newsandbox
```
