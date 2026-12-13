# `newlinestest.asm` — send N line feeds with one `sys_write`

| | |
| --- | --- |
| Chapter | 10 |
| Entry point | `main` |
| Link | libc: `gcc newlinestest.o -o newlinestest -no-pie` |
| CMake target | `ch10_newlinestest` |
| Test case | `ch10-newlinestest` |

Demonstrates a "procedure with data attached": fifteen `LF` bytes are defined
**inside** `.text`, right after the routine that uses them, instead of in
`.data`. One `sys_write` then emits as many of them as the caller asks for.

## What it does

```
newlines:
    cmp rdx,15        ; count in RDX, 1..15
    ja  .exit         ; more than 15 → do nothing
    mov rsi,EOLs
    mov rax,1
    mov rdi,1
    syscall           ; sys_write(1, EOLs, RDX)
.exit:
    ret

EOLs db 10,10,10,10,10,10,10,10,10,10,10,10,10,10,10

main:
    mov rbp,rsp
    mov rdx,7
    call newlines
    mov rax,60 / mov rdi,0 / syscall
```

`main` asks for seven newlines and exits, so the program's entire output is
seven `0Ah` bytes.

## Notes

* The `.text` placement works because these bytes are only ever *read*:
  `sys_write` fetches them through the pointer in `RSI`, and the CPU never
  stores to them. Store to `EOLs` and you would take a `SIGSEGV`, because the
  linker maps the code segment read-only — which is exactly why the book calls
  this a demonstration and not a pattern.
* `EOLs` needs no `db` label colon; NASM accepts labels without a colon when
  followed by a directive.
* The header comment still says `INT 80h sys_write`; the code has been updated
  to the x86-64 `syscall` form.
* The procedure preserves no registers: it clobbers `RAX`, `RDI`, `RSI`, `RDX`,
  `RCX` and `R11` (the last two because `syscall` does). The caller passes the
  count in `RDX`, which doubles as the length argument — that is the point of
  the design.
* `main` exits through `sys_exit`, so the output is flushed by the kernel write
  and nothing is buffered.

## Build and run

```bash
cmake --build build --target ch10_newlinestest
./build/bin/ch10_newlinestest/newlinestest | od -An -t u1
```

```
 10 10 10 10 10 10 10
```
