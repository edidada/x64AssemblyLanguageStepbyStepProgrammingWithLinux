# `charsin.asm` — `fgets` and `scanf` from assembly

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc charsin.o -o charsin -no-pie` |
| CMake target | `ch12_charsin` |
| Test case | `ch12-charsin` |

Two ways of reading from the keyboard: `fgets` into a bounded buffer (safe,
keeps the newline) and `scanf("%d")` into an integer (parses, stops at the first
non-digit). Both are libc calls with the same register conventions as `printf`.

## What it does

| Stage | Call | Arguments |
| --- | --- | --- |
| Prompt | `printf` | `RDI` = `SPrompt` |
| Read text | `fgets` | `RDI` = `InString` (128-byte buffer), `RSI` = 72, `RDX` = `[stdin]` |
| Show text | `printf` | `RDI` = `SShow` (`"The string you entered was: %s"`), `RSI` = `InString` |
| Prompt | `printf` | `RDI` = `IPrompt` |
| Read number | `scanf` | `RDI` = `"%d"`, `RSI` = `IntVal` |
| Show number | `printf` | `RDI` = `IShow` (`"…%5d"`), `RSI` = `[IntVal]` |

## Notes

* `[stdin]` is a **load through a symbol**: `stdin` is a `FILE *` variable in
  libc's data, so `mov rdx,[stdin]` fetches the pointer `fgets` wants as its
  third argument. This absolute addressing is one more reason the program must
  be linked `-no-pie`.
* The `fgets` limit is 72 while the buffer is 128 bytes, which shows the point
  of the argument: it caps how much of the buffer can be used, not how much was
  allocated.
* `fgets` keeps the newline the user typed, and `SShow` ends with another `10`
  before its `0` — so the echoed line is followed by a blank line. Two newlines,
  one from the buffer and one from the format.
* `scanf("%d")` leaves the newline in the input stream; that is why a following
  `fgets` in a longer program would see an empty line first.
* `%5d` right-aligns the number in five columns — with 123 the output is
  `  123`, which the tests assert.
* `IntVal` is reserved with `resq` (8 bytes) but `%d` writes only four; the
  upper half stays zero.
* None of the five calls clears `RAX` first, so the variadic `printf` calls run
  with `AL` set to whatever `fgets`/`scanf` returned (a pointer, so nonzero).
  The ABI wants `AL = 0` here. It survives only because the frame is 16-byte
  aligned, so glibc's `movaps` spill of the XMM registers does not fault.
* `main` ends with `ret`, so the exit status is leftover `rax` — the length of
  the last line printed, not 0.

## Build and run

```bash
cmake --build build --target ch12_charsin
./build/bin/ch12_charsin/charsin
```

```
Enter string data, followed by Enter: hello
The string you entered was: hello

Enter an integer value, followed by Enter: 123
The integer value you entered was:   123
```
