# Chapter 9 — Converting binary values to text

Two programs that turn bytes into printable text: a hexadecimal dumper built on
a lookup table and `LEA`, and a character translator built on `XLAT`.

## Programs

| File | What it shows | CMake target | Test case |
| --- | --- | --- | --- |
| [`hexdump1gcc/hexdump1gcc.asm`](hexdump1gcc/hexdump1gcc.md) | Reads 16 bytes at a time and prints one line of hex pairs. `Digits db "0123456789ABCDEF"` maps a nybble to a character; `lea rdx,[rdx*2+rdx]` multiplies the byte counter by 3 to find the slot for each pair inside the `" XX XX …"` template | `ch09_hexdump1gcc` | `ch09-hexdump1gcc` |
| [`xlat1gcc/xlat1gcc.asm`](xlat1gcc/xlat1gcc.md) | Translates a 1024-byte block through the 256-entry `UpCase` table with `xlat`, so every lowercase letter becomes uppercase and every non-printable character becomes a space except `LF` (`0Ah`) and `HT` (`09h`); status lines go to descriptor 2 | `ch09_xlat1gcc` | `ch09-xlat1gcc` |

## Details worth noticing

* Both programs pick the output character out of a table instead of computing
  it, which is the chapter's theme: a 16-byte table replaces division, and a
  256-byte table replaces a chain of comparisons.
* `hexdump1gcc` loops with `jna Scan`, i.e. while `rcx <= bytes_read`, so it
  dumps **one byte past** the data that was read. On a fresh process that byte
  is 0, which is why the expected output ends in an extra `00` pair.
* For a full 16-byte block that off-by-one makes the loop write at
  `HexStr+49` and `HexStr+50`, past the 49-byte line template and into the
  `Digits` table. It is a latent bug in the book's listing; the test feeds 14
  bytes so the dump stays inside the template.
* `xlat1gcc` ships a second table, `Custom`, that leaves printable characters
  alone. Replacing `mov rbx,UpCase` with `mov rbx,Custom` switches behaviour
  without touching anything else.
* The `Processing... / ...done!` markers are written to `RDI = 2`, so they
  never contaminate the translated data on stdout — the test checks the two
  streams separately.
