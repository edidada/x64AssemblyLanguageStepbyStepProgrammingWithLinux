# `xlat1gcc.asm` — character translation with `XLAT`

| | |
| --- | --- |
| Chapter | 9 |
| Entry point | `main` |
| Link | libc: `gcc xlat1gcc.o -o xlat1gcc -no-pie` |
| CMake target | `ch09_xlat1gcc` |
| Test case | `ch09-xlat1gcc` |

Translates a stream through a 256-entry table: every lower-case letter becomes
upper case, every non-printable character becomes a space, except tab and line
feed. Status messages go to stderr so they never mix with the data.

## What it does

1. Writes `Processing...` to descriptor 2 (`rdi=2`).
2. Reads up to 1024 bytes into `ReadBuffer`; `mov rbp,rax` keeps the count
   (the frame pointer is used as a scratch register here).
3. For each byte, walking **backwards** from the end of the block:
   ```
   xor rax,rax
   mov al,byte [rdx-1+rcx]   ; rdx = buffer, rcx = count
   xlat                      ; AL = [RBX + AL]
   mov byte [rdx-1+rcx],al
   dec rcx
   jnz translate
   ```
   `RBX` points at `UpCase`, so `XLAT` replaces the byte with the table entry
   for its value, in place.
4. Writes the whole translated block to descriptor 1.
5. At EOF, writes `...done!` to descriptor 2.

## The two tables

Both are 256 bytes, indexed by the raw character value:

* `UpCase` — used by the code as shipped. Non-printables become `20h`, except
  `09h` (tab) and `0Ah` (LF) which pass through; `41h`–`5Ah` are themselves; the
  lower-case block at `61h`–`7Ah` maps to the upper-case block; `7Fh` and
  everything above `7Fh` become `20h`.
* `Custom` — the "stock" table: every printable character maps to itself, so it
  only scrubs the non-printables. Swap the name in `mov rbx,UpCase` to use it,
  and the program becomes a cleaner rather than a case converter.

## Notes

* `xlat` is implicitly `[RBX + AL]` — no operands, nothing else. That is why the
  table address must live in `RBX` and the index in `AL`, and why `RAX` is
  zeroed first (only the low byte is used as an index, and `AL` alone is fine).
* The loop counts down instead of up only to make the `dec`/`jnz` pair smaller;
  the transformation is order-independent.
* Using `RBP` as a counter is legal but destroys the frame; `main` never uses it
  again, and it ends with `ret`.
* If the output file is not specified the translated text goes to stdout; the
  status lines are on stderr either way, which is why the test can assert them
  separately.
* `locksley.txt` and `locksup.txt` are the sample inputs: the first is the poem
  in mixed case, the second the expected upper-case result.

## Build and run

```bash
cmake --build build --target ch09_xlat1gcc
./build/bin/ch09_xlat1gcc/xlat1gcc < locksley.txt > locksup.txt
```

```
printf 'Hello\n' | ./build/bin/ch09_xlat1gcc/xlat1gcc
HELLO
```

(the `Processing...` / `...done!` lines appear on the terminal, not in the
piped stdout.)
