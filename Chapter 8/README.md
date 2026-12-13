# Chapter 8 — Reading and writing through file descriptors

Three programs that move bytes between the kernel and the process: one reprint
of `eatsyscall`, and two "uppercasers" that filter standard input to standard
output using raw `sys_read` / `sys_write` on descriptors 0 and 1.

## Programs

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| [`eastsyscall/eatsyscall.asm`](eastsyscall/eatsyscall.md) | The Chapter 5 program again, as the chapter's starting point | `ch08_eastsyscall` | `ch08-eastsyscall` |
| [`uppercaser1gcc/uppercaser1gcc.asm`](uppercaser1gcc/uppercaser1gcc.md) | One-character-at-a-time filter: read 1 byte into `Buff`, compare against `61h`/`7Ah`, `sub byte [Buff],20h`, write 1 byte back; loop until `sys_read` returns 0 (EOF) | `ch08_uppercaser1gcc` | `ch08-uppercaser1gcc` |
| [`uppercaser2gcc/uppercaser2gcc.asm`](uppercaser2gcc/uppercaser2gcc.md) | The same job done in blocks: read up to 128 bytes, walk the buffer backwards with `cmp byte [r13+rbx]`, convert, then write the whole block | `ch08_uppercaser2gcc` | `ch08-uppercaser2gcc` |

## Details worth noticing

* `uppercaser1gcc` makes one kernel call per character, which is the point: it
  shows why buffering exists. Its `Exit:` label is a `ret`, and the `mov
  rax,60` block after it is dead code kept from an earlier draft.
* `uppercaser1gcc` uses `jb Write` / `ja Write` so that everything outside
  `a`-`z` — digits, punctuation, `CR`, `LF` — passes through untouched.
* `uppercaser2gcc` keeps the byte count in `R12` and the buffer base minus one in
  `R13` across the scan; that `dec r13` is what makes `[r13+rbx]` address
  `Buff+rbx` while `rbx` counts down to 1. Both are callee-saved registers the
  program never restores, which is technically an ABI violation; it is harmless
  because `main` never returns a value anyone uses, but it is why the code works
  in the book and would be wrong inside a library.
* The sample input `uppercaser2gcc/testfile.txt` and the seven-byte
  `uppercaser1gcc/gazabo.txt` are the book's test files; the test suite feeds
  its own fixed lines so the expected output is byte exact.
