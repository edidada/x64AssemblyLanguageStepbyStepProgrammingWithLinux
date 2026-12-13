# `timetest.asm` — clock, `ctime`, `localtime`, and elapsed seconds

| | |
| --- | --- |
| Chapter | 12 |
| Entry point | `main` |
| Link | libc: `gcc timetest.o -o timetest -no-pie` |
| CMake target | `ch12_timetest` |
| Test case | `ch12-timetest` |

Four time functions in one program: `time()` reads the clock, `ctime()` turns it
into a printable string, `localtime()` fills libc's `struct tm`, and a second
`time()` call subtracted from the first reports elapsed seconds. The point of
the exercise is that a `struct tm` lives at a fixed byte offset and is copied
into your own buffer with `REP MOVSD`.

## What it does

| Stage | Call | Registers in / out |
| --- | --- | --- |
| Read clock | `time(NULL)` | `RDI` = 0 → `RAX` = `time_t` (seconds since epoch), saved to `OldTime` |
| To string | `ctime(&OldTime)` | `RDI` = address → `RAX` = pointer to `"Www Mmm dd hh:mm:ss yyyy\n\0"`, printed with `%s` |
| To struct | `localtime(&OldTime)` | `RDI` = address → `RAX` = pointer to libc's **static** `tm` |
| Copy struct | `REP MOVSD` | 9 dwords from that pointer into `TmCopy` |
| Print year | `printf("%d")` | `[TmCopy+20]` + 1900 |
| Wait | `getchar()` | blocks until Enter |
| Elapsed | `time(NULL)` − `OldTime` | printed with `%d` |

## Why `TmCopy` and why offset 20

`localtime` returns a pointer into libc's own static buffer — every later call
overwrites it. Copying the nine dwords into local storage (`TmCopy resd 9`) is
the book's way of saying "this structure is 36 bytes, and if you want to keep
it, take a copy".

`struct tm` on Linux is:

| Offset | Field | Note |
| --- | --- | --- |
| 0 | `tm_sec` | 0–59 |
| 4 | `tm_min` | |
| 8 | `tm_hour` | |
| 12 | `tm_mday` | 1–31 |
| 16 | `tm_mon` | **0–11** |
| 20 | `tm_year` | **years since 1900** |
| 24 | `tm_wday` | 0–6, Sunday = 0 |
| 28 | `tm_isdst` | |
| 32 | `tm_gmtoff` | glibc extension, 36th byte |

The two quirks the listing shows off: `tm_mon` is zero-based (July is 6), and
`tm_year` needs `add rdx,1900`.

## Notes

* `mov rdx,[TmCopy+20]` loads a **qword** from a dword field, so the upper 32
  bits come from the adjacent `tm_wday`/`tm_isdst` dwords — normally zero on
  glibc because `tm_isdst` is 0 or 1, but the value is read as 8 bytes and then
  added to 1900 and passed as `%d`, which truncates. Correct but sloppy; `mov
  edx,[TmCopy+20]` would be exact.
* `rep movsd` needs `cld` first — the listing does it, unlike
  `movsbdemogcc`, which leaves `DF` set on purpose.
* `ctime` returns a string that **already ends with a newline**, and the format
  `"…It's %s"` ends with another `10`, so the printed time is followed by a
  blank line. This is visible in the golden output.
* `sub rax,[OldTime]` uses the absolute 64-bit form; on a non-PIE build this
  encodes as a 32-bit displacement — one more reason the target is
  `asm_libc_program` with `-no-pie`.
* The elapsed value is always 0 in the test, because the harness feeds the
  newline immediately. Run it by hand and wait a few seconds to see a real
  number.
* `strftime` and `difftime` are declared `extern` but never called — leftovers
  from the C source this listing was adapted from.
* `TmCopy` is `resd 9` = 36 bytes, which covers `tm_gmtoff`; the `tm_zone`
  pointer that follows in glibc's struct is deliberately not copied.
* Ends with `ret`, so the exit status is whatever `printf` last returned.

## Build and run

```bash
cmake --build build --target ch12_timetest
echo | ./build/bin/ch12_timetest/timetest
```

```
Hey, what time is it?  It's Sun Dec 13 10:26:41 2026

The year is 2026.

Press enter after a few seconds: A total of 0 seconds has elapsed since program began running.
```
