# x64 Assembly Language Step-by-Step — companion code

[![build-and-test](https://github.com/edidada/x64AssemblyLanguageStepbyStepProgrammingWithLinux/actions/workflows/build.yml/badge.svg?branch=main)](https://github.com/edidada/x64AssemblyLanguageStepbyStepProgrammingWithLinux/actions/workflows/build.yml)

The example programs from **Jeff Duntemann, _x64 Assembly Language Step-by-Step:
Programming with Linux_ (4th edition, Wiley)**, extracted from the publisher's
`Companion code.zip` and given a portable CMake build plus a black-box test
suite that runs in GitHub Actions.

The original 1999-era `makefile`s and one `YASMmakefile` are kept next to each
program for reference. Nothing else about the sources was rewritten.

## Platform: Linux x86-64 only

These are ELF objects full of Linux system calls (`rax` = 0/1/2/60) and glibc
calls. There is no Windows or macOS port of this code to build: Windows would
need MASM/NASM with `kernel32` or the Win64 ABI, macOS would need Mach-O,
`libSystem` and a different syscall convention. `CMakeLists.txt` therefore
skips target generation on other platforms with a warning instead of failing.

## Layout

| Path | Contents |
| --- | --- |
| `Chapter 5/` … `Chapter 12/` | One directory per program, exactly as shipped |
| `cmake/AsmTargets.cmake` | Build helpers for the two link flavours |
| `tests/run_companion_tests.py` | Test runner and every expected output |
| `.github/workflows/build.yml` | Configure → build → `ctest` on Ubuntu 22.04, 24.04 and 26.04 |

Running three Ubuntu images rather than one is deliberate: they carry glibc
2.35, 2.39 and the 26.04 generation, and the 22.04 image is what exposed the
stack-alignment bug in `textfile` described below.

Not every `.asm` file is a program:

* `Chapter 7/kangaroo`, `Chapter 7/newsandbox` — debugger sandboxes with no real
  entry/exit path, so they are assembled but not linked.
* `Chapter 11/movsbdemogcc` — ends with a `nop` and no `ret`; running it falls
  off the end of `main` into whatever bytes follow, so it is assembled only.
* `Chapter 10/textlib`, `Chapter 10/textlibgcc`, `Chapter 12/linlib` — procedure
  libraries, assembled as objects and linked into `hexdump3`, `hexdump3gcc` and
  `textfile` respectively.

## Chapter guides

Each chapter directory has a `README.md` describing what its listings
demonstrate, which CMake target builds them and which test case covers them.
Every individual program also has its own guide, next to its source, named after
the `.asm` file — `Chapter 10/hexdump3/hexdump3.md`, `Chapter 12/textfile/linlib.md`
and so on. Those go line by line through the data layout, the registers each
routine expects, the book's bugs and the exact expected output. The chapter
tables link straight to them.

| Chapter | Theme |
| --- | --- |
| [Chapter 5](Chapter%205/README.md) | `sys_write` / `sys_exit`, a program with no C runtime |
| [Chapter 6](Chapter%206/README.md) | The same program linked with `gcc` and entered at `main` |
| [Chapter 7](Chapter%207/README.md) | Debugger sandboxes, patching `.data` in place |
| [Chapter 8](Chapter%208/README.md) | Reading and writing through descriptors 0 and 1 |
| [Chapter 9](Chapter%209/README.md) | Converting binary to hex with lookup tables and `XLAT` |
| [Chapter 10](Chapter%2010/README.md) | Macros, procedures, and separate/`%INCLUDE` libraries |
| [Chapter 11](Chapter%2011/README.md) | `MOVS`/`STOS`/`SCAS` and a fake screen buffer |
| [Chapter 12](Chapter%2012/README.md) | Calling glibc: `printf`, `fgets`, `rand`, `time`, FILE I/O |

The publisher's errata is transcribed at [docs/errata.md](docs/errata.md).

## Build and test

Dependencies: NASM ≥ 2.14, GCC, CMake ≥ 3.20, Python 3.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build --parallel
ctest --test-dir build --output-on-failure
```

Every binary lands in `build/bin/<target>/`, keeping the book's file names even
where two chapters ship the same program name (`eatsyscall` in Chapters 5 and 8).

## How the build maps onto the book's commands

* **Freestanding programs** (`eatsyscall`, `eatmacro`, `hexdump3`, `showargs2`,
  `vidbuff1`) export `_start` and only use `syscall`. The book links them with
  `ld`; CMake links them with `gcc -nostdlib -static -no-pie`, which produces
  the same kind of static executable without a C runtime.
* **libc programs** export `main` and call into glibc. They are linked with
  `gcc -no-pie`, because the sources address data symbols absolutely
  (`mov rdx,[stdin]`, `mov rsi,[answernum]`), which PIC/PIE relocations reject.
* `hexdump3gcc` pulls its library in with `%INCLUDE`, so its target adds
  `-IChapter 10/textlibgcc` to the NASM command line.
* `Chapter 10/hexdump3/hexdump3.asm` declared `GLOBAL _start:` (stray colon),
  which NASM rejects; it is now `GLOBAL _start`.
* `Chapter 12/textfile/textfile.asm` — `diskhelp`, `memhelp` and `randline`
  adjust `rsp` by 8 bytes so glibc is called with the ABI's 16-byte stack
  alignment. Without it, glibc 2.35 on Ubuntu 22.04 faults inside `fopen` and
  `printf` (a `movaps` on a misaligned stack); 24.04 happened to survive.

## What the tests assert

`tests/run_companion_tests.py` runs each binary in a throw-away directory and
compares byte-exact stdout/stderr, exit status, and files the program creates:

* conversion programs (`uppercaser*`, `xlat1gcc`, `hexdump*`) are fed a fixed
  input and must reproduce the exact transformed bytes, including the character
  the hexdump loop reads one byte past the buffer;
* full-screen programs (`eatmacro`, `eattermgcc`, `showchargcc`, `vidbuff1`) must
  emit the exact ANSI escape sequence (`ESC[2J`, `ESC[12;33H`, …) and the exact
  81 × 25 byte screen buffer;
* glibc programs (`answer`, `charsin`, `fgetstest`, `showargs3`, `textfile`,
  `timetest`) must print the expected text, and `textfile` must write
  `testeroo.txt` with the expected three lines;
* `randtest` is checked structurally (labels plus a 70-character random string)
  and `timetest` by pattern, since both depend on the clock and on `rand()`.

Programs that `ret` straight back into glibc from `main` never set `eax`, so
their exit status is whatever `rax` happened to hold (66 after a hexdump
`PrintLine`, the length of the last line printed by `printf`, …). Those cases only
require that the process was not killed by a signal; the byte-exact output is
still enforced.

`eatlibc` leaves through `sys_exit` right after `puts()`, so libc never flushes
a piped stdout; that one case runs under `stdbuf -o0`.

Add a case by appending a dict to `CASES`; CMake picks the new name up at
configure time and registers it as its own CTest test.

## Differences from the publisher's zip

* Prebuilt ELF executables, `.o` and `.lst` files were removed; CMake rebuilds
  them and `.gitignore` keeps them out of the repository.
* `Errata.docx` was converted to [docs/errata.md](docs/errata.md); the Word
  original is not tracked.
* Added `CMakeLists.txt` per chapter, `cmake/AsmTargets.cmake`, the test runner,
  the GitHub Actions workflow, the chapter guides and `docs/`.
* The two PDFs that ship in the zip (`x64ASMSBS-Chapter9.pdf`,
  `x64ASMSBS-TOC.pdf`) are kept as shipped; they are the publisher's material,
  included here only because they came with the companion archive.

The assembly sources remain © Jeff Duntemann; they are reproduced here as the
book's companion code for study alongside the text.
