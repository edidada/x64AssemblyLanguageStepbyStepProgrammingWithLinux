# `textfile.asm` — writing a text file with `fopen`/`fprintf`/`fclose`

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc textfile.o linlib.o -o textfile -no-pie` |
| CMake target | `ch12_textfile` |
| Test case | `ch12-textfile-args`, `ch12-textfile-help`, `ch12-textfile-random` |

The book's largest program: three modes of operation (help, user-supplied text,
random text), argument concatenation with `MOVSB`, and a whole file written
through libc's `FILE *`. It also links a second object file, `linlib.asm`, for
the random-number seed and the 6-bit generator.

## Three modes

| Command line | Mode | What happens |
| --- | --- | --- |
| `textfile` | help | `diskhelp` opens `helptextfile.txt` and streams it; if that fails, `memhelp` prints the five hard-coded lines |
| `textfile 3 hello world` | user text | args 2…n are concatenated into `Buff` with `MOVSB`, then `testeroo.txt` gets 3 lines of `Line # N: <text>` |
| `textfile 5` | random text | `randline` fills a 64-character line from `CharTbl` using `pull6`, then the same write loop |

A first argument that is not a number prints `Err1` and exits.

## Control flow

```
main:  push rbp / mov rbp,rsp / and rsp,-16
       r12 = argc, r13 = argv
       call seedit                       ; from linlib
       cmp r12,1 / ja chkarg2
       call diskhelp                     ; argc == 1 -> help
chkarg2: sscanf(argv[1], "%d", &IntBuffer)
       cmp rax,1 / je chkdata / else Err1
chkdata: r15 = line count
       cmp r12,3 / jae getlns
       call randline                     ; argc == 2 -> random text
getlns: r14 = 2, rdi = Buff, rax = 0, cld
       grab:  copy bytes of argv[r14] with MOVSB until 0
              then append ' ' and move to the next argument
              stop at BUFSIZE (64) characters or at argc
       addnul: Buff[rdi] = 0
genfile: fopen("testeroo.txt","w") -> rbx
writeline: fprintf(rbx, "Line # %d: %s\n", line#, Buff) until r15 == 0
closeit: fclose(rbx)
gohome:  mov rsp,rbp / pop rbp / ret
```

## The concatenation loop

`getlns` skips args 0 and 1 (program name and line count), then for each
remaining argument copies characters one at a time with `MOVSB`, incrementing
`RAX` as the running character count and comparing it against `BUFSIZE`. When an
argument ends, a **space** is stored and the destination pointer advanced —
that space is what makes the file's lines end with `hello world ` and a trailing
blank, which the test asserts byte for byte.

`Buff` is declared `resb BUFSIZE+5` (69 bytes) and the NUL is written at the
current `RDI`, so the over-allocation covers the space plus the terminator.

## Notes

* **Three `sub rsp,8` / `add rsp,8` pairs were added** in `diskhelp`, `memhelp`
  and `randline`. Each is a routine entered by `call` from a frame that is
  already 16-byte aligned, which leaves `RSP % 16 == 8` inside it — and glibc's
  `printf`/`fopen` prologues use `movaps` on that misalignment. On glibc 2.35
  (Ubuntu 22.04) `textfile` died with `SIGSEGV` in the help path until the frame
  was padded. Without the fix the program "works" on newer glibc by luck.
* `diskhelp` takes the help filename from the global `DiskHelpNm`, even though
  its comment says the name arrives in `RBX` and `main` dutifully loads `RBX`
  before the call. The `mov rbx,DiskHelpNm` in `main` is dead.
* The five help lines must all be exactly `HELPSIZE` bytes, because `memhelp`
  advances `RBX` by that constant and stops when the next 8 bytes read as zero
  (`HelpEnd dq 0`). The trailing spaces on the last two lines are there to
  pad them to that length — shorten one and the loop starts printing the
  remainder of the following line.
* `HELPLEN` (72 bytes per disk help line) and `HELPSIZE` are different constants
  with different jobs; they are not required to match.
* `showerr` is never called — dead code left from a revision that routed errors
  through a pointer in `RAX`.
* `randline` puts its terminating NUL at `Buff+BUFSIZE+1` (offset 65, one past
  the last character) before filling, and fills **downward** (`dec rbx` first),
  so the string reads left to right once complete.
* `fopen`'s return value is checked nowhere: if `testeroo.txt` cannot be created,
  `fprintf` writes into a null `FILE *`. The help path is the only one that
  tests `fopen` for null.
* `mov r15,[IntBuffer]` loads the line count as a **qword** while `sscanf("%d")`
  wrote only a dword; the upper half is the zero padding NASM emits after the
  `resq`, so the count is right as long as it stays below 4 billion.
* Exit status is `rax` after `fclose`/`printf`; the tests accept any value as
  long as the process is not killed.

## Build and run

```bash
cmake --build build --target ch12_textfile
cd /tmp && /path/to/textfile 3 hello world
cat testeroo.txt
```

```
Line # 1: hello world 
Line # 2: hello world 
Line # 3: hello world 
```

With no arguments the program prints the help text; with only a number it writes
a randomly generated line repeated that many times.
