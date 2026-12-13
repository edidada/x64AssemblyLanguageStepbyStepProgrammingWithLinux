# Chapter 12 — Calling glibc from assembly

The second half of the book's argument: once you accept the C library, assembly
gets shorter. These programs call `printf`, `scanf`, `fgets`, `puts`, `rand`,
`time`, `fopen`, `fprintf` and friends, passing arguments in `RDI`, `RSI`,
`RDX`, `RCX`, `R8`, `R9` and — for variadic calls — `AL` = the number of vector
registers used.

## Programs

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| [`answer/answer.asm`](answer/answer.md) | `printf` with a format string plus three integer arguments; `rax` = 0 before the call because no SSE registers are passed | `ch12_answer` | `ch12-answer` |
| [`charsin/charsin.asm`](charsin/charsin.md) | `fgets` into a bounded 128-byte buffer using the `stdin` FILE pointer, `printf("%s")`, then `scanf("%d")` into a quadword | `ch12_charsin` | `ch12-charsin` |
| [`eatlibc/eatlibc.asm`](eatlibc/eatlibc.md) | The smallest libc call: `puts` with one argument, then `sys_exit` — which skips libc's flush entirely | `ch12_eatlibc` | `ch12-eatlibc` |
| [`fgetstest/fgetstest.asm`](fgetstest/fgetstest.md) | `fgets` limited to the buffer size, then `printf` of the result, no added newline | `ch12_fgetstest` | `ch12-fgetstest` |
| [`randtest/randtest.asm`](randtest/randtest.md) | `srand(time(NULL))`, then seven entry points (`pull31`, `pull20`, `pull16`, `pull8`, `pull7`, `pull6`, `pull4`) called through a function pointer in `R13`, filling a 72-quadword stash; finally a 70-character string picked from the 64-character `CharTbl` | `ch12_randtest` | `ch12-randtest` |
| [`showargs3/showargs3.asm`](showargs3/showargs3.md) | `argc`/`argv` straight from `main`'s `RDI`/`RSI`, printed with `printf("Argument %d: %s")` — the same job as Chapter 11's `showargs1`, in a dozen lines | `ch12_showargs3` | `ch12-showargs3` |
| [`textfile/textfile.asm`](textfile/textfile.md) + [`textfile/linlib.asm`](textfile/linlib.md) | Full FILE I/O round trip: `sscanf` the line count from `argv[1]`, join the remaining arguments into one line, `fopen("testeroo.txt","w")`, `fprintf` it N times, `fclose`. With no arguments it falls back to `helptextfile.txt`, and to a built-in help message when that file is missing | `ch12_textfile` | `ch12-textfile-args`, `ch12-textfile-help`, `ch12-textfile-random` |
| [`timetest/timetest.asm`](timetest/timetest.md) | `time`, `ctime` for a printable stamp, `localtime` copied out of libc's static `tm` with `rep movsd`, the year read from offset 20, `getchar` to pause, then a second `time()` subtracted from the first for the elapsed seconds | `ch12_timetest` | `ch12-timetest` |
| [`textfile/linlib.asm`](textfile/linlib.md) | The library behind `textfile`: `seedit`, `pull31`/`pull16`/`pull8`/`pull7`/`pull6`/`pull4`, and `newline`, which prints n line feeds by pointing `printf` at offset `10-n` of a ten-`LF` block | linked into `ch12_textfile` | via `ch12-textfile-*` |

## Details worth noticing

* **`AL` is part of the variadic ABI.** `answer`, `fgetstest` and `textfile`
  zero `RAX` before every `printf`/`sscanf`/`fprintf`; the other listings do not,
  and survive only because their frames happen to be 16-byte aligned. Forget
  `AL = 0` on an unaligned stack and glibc dumps the SSE registers with
  `movaps` and faults.
* `answer.asm` loads `mov rsi,[answernum]` — eight bytes from a four-byte
  `dd` — which works only because the following bytes are zero. `%d` reads the
  low half anyway.
* `charsin.asm` uses `%5d` for the integer, so 123 prints as `  123`; the test
  checks that padding.
* `eatlibc` calls `puts` and then `sys_exit`, so a piped stdout never gets
  flushed and the message disappears. Under a terminal it appears, because
  stdout is line-buffered there. The test runs it as `stdbuf -o0 ./eatlibc`.
* `randtest` prints "numbners" seven times: that typo is in the book's source
  and is asserted as-is.
* `randtest`'s `shownums` passes the sixth integer on the stack and cleans it
  up with `add rsp,8` — the only place in the chapter where a variadic call
  needs more than the six register arguments.
* `textfile` writes `Line # %d: %s` where the text buffer is the arguments
  joined by single spaces, so `textfile 3 hello world` produces
  `Line # 1: hello world ` (trailing space included).
* The book's `diskhelp` / `memhelp` / `randline` are entered by `call` with
  `RSP % 16 == 8` and then call into glibc from that misaligned state, which
  faults inside `fopen` and `printf` at a `movaps` on glibc 2.35 (Ubuntu 22.04).
  Each now does `sub rsp,8` / `add rsp,8` around its body; that is the only
  functional change to the chapter's listings.
* `timetest` declares `strftime` and `difftime` but calls neither; the printable
  stamp comes from `ctime`, which returns a pointer to libc's static buffer
  (hence the copy of the `tm` struct).
