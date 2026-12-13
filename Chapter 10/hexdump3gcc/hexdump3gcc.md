# `hexdump3gcc.asm` — the dumper as a single unit via `%INCLUDE`

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `main` |
| Link | libc: `gcc hexdump3gcc.o -o hexdump3gcc -no-pie` |
| CMake target | `ch10_hexdump3gcc` |
| Test case | `ch10-hexdump3gcc` |

The third way to "have a library": `%INCLUDE "textlibgcc.asm"` pastes the whole
library into the source before assembly, so the result is one object file with
everything in it. No `EXTERN`, no `GLOBAL`, no linker work — and no way to
rebuild the library without rebuilding the program.

## What it does

```
SECTION .text
%INCLUDE "textlibgcc.asm"
GLOBAL main

main:
    call LoadBuff           ; defined above, in the included text
    ...scan loop calling DumpChar...
    ...PrintLine every 16 bytes...
    ret                     ; back to glibc's startup code
```

The loop is the same driver as `hexdump3.asm`, except that it ends with `ret`
(glibc is linked) instead of `sys_exit`.

## Why `%INCLUDE` needs `-I`

`textlibgcc.asm` sits in a sibling directory, so NASM cannot find it relative to
the current source file. The CMake target therefore adds the include path:

```
target_compile_options(ch10_hexdump3gcc PRIVATE -I.../Chapter 10/textlibgcc)
```

which becomes `nasm ... -I"…/Chapter 10/textlibgcc" hexdump3gcc.asm`. Without it
the build fails with `unable to open include file 'textlibgcc.asm'`.

## Notes

* `textlibgcc.asm` has **no** `GLOBAL` directives and cannot be assembled usefully
  on its own: it exists only to be included. `textlib.asm` is its `EXTERN`-friendly
  twin. The build still assembles `textlibgcc.asm` as a separate object, purely
  to catch syntax errors early.
* Because everything lands in one section set, `Buff` and `DumpLine` are
  ordinary local labels here; there is no relocatable symbol for either.
* SASM does not support separate assembly, which is exactly why the book gives
  this `%INCLUDE` variant: it lets IDE users run the same example.
* Output is identical to `hexdump2gcc` and `hexdump3`. The exit status, however,
  is leftover `rax` (66 after `PrintLine`'s `sys_write`), because `main` just
  `ret`s.

## Build and run

```bash
cmake --build build --target ch10_hexdump3gcc
printf 'Hello, World!\n' | ./build/bin/ch10_hexdump3gcc/hexdump3gcc
```

```
 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00 |Hello, World!...|
```
