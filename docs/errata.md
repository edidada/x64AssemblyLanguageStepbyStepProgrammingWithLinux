# Errata

The publisher's errata for *x64 Assembly Language Step-by-Step: Programming with
Linux* (4th edition), converted from the `Errata.docx` that ships alongside the
companion code. The original table has an empty `Print Run` column; it is
omitted here.

| Chapter | Page | Details | Date |
| --- | --- | --- | --- |
| 5 | 127 | The text says `testerr.asm: 20: symbol 'evx' is undefined`. It should say `testerr.asm: 20: symbol 'rvx' is undefined`. | 30-Sep-24 |
| 5 | 140 | The text says "Here, NASM will assemble the source file eatsyscall.asm to the object code file **eatdemo.o**." It should say "…to the object code file **eatsyscall.o**." | 28-Aug-24 |
| 6 | 166 | The text says `ld -o eatsyscall.o eatsyscall`. It should say `ld -o eatsyscall eatsyscall.o`. | 30-Sep-24 |
| 7 | 204 | The code near the top of the page is technically correct, but see the note below about `DIV`. | 20-Sep-2024 |
| 8 | 218 | The names of the variables in the definitions must each be followed by a colon. | 30-Sep-24 |
| Introduction | xxxiv | Insert at the end of the page: **Publisher's Note** — The author's listings that accompany this book are available from the author's website at www.contrapositivediary.com under his heading "My Assembly Language Books." | — |

## Chapter 7, page 204: the high half of a `DIV` dividend

The code is technically correct. However, when you use `DIV` with 64-bit
registers, make sure you have no "garbage" values in `RDX`, as the dividend is
passed to `DIV` in `RDX:RAX`. If there's a random value in `RDX`, your dividend
will not be what you expect, and the `DIV` operation itself may crash your
program.

This is true for 16-bit and 32-bit divisions as well, both of which expect the
"high" half of the dividend in the `DX` or `EDX` registers as appropriate.
Unless your dividend is a big enough value to require placing it in two
registers, zero the high register first. Whether you put a value in the high
register or not, the CPU takes the high register into account when executing
`DIV`.
