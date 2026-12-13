# `vidbuff1.asm` — a bar chart in a fake screen buffer

| | |
| --- | --- |
| Chapter | 11 |
| Entry point | `_start` |
| Link | freestanding: `ld -o vidbuff1 vidbuff1.o` |
| CMake target | `ch11_vidbuff1` |
| Test case | `ch11-vidbuff1` |

The same 81 × 25 buffer as `showchargcc`, used as a chart: the fourteen byte
values in `Dataset` become horizontal bars, with a ruler on top, a ruler under
the last bar and a centred caption, then the whole buffer is written to the
terminal in one `sys_write`.

## What it does

| Routine | Instruction focus | Job |
| --- | --- | --- |
| `ClearTerminal` | `sys_write` | `ESC[2J` + `ESC[01;01H` |
| `ClrVid` | `REP STOSB` | fill with spaces, restore `LF` at every 81st byte |
| `Ruler` | `STOSB` + `LOOP` | `1234567890…` across a row |
| `WrtLn` | `REP MOVSB` | copy a string to a 1-based X,Y position, centered by `(COLS - length)/2` |
| `WrtHB` | `REP STOSB` | draw a bar of `HBARCHR` (196) of length `RCX` at X,Y |
| `Show` | `sys_write` | dump `COLS*ROWS` bytes |

`main` draws the top ruler, centres `Data current as of 5/13/2023` on row 20, then
walks `Dataset` from `STRTROW = 2` downward, one bar per value, and closes with
a bottom ruler on the row after the last bar.

## Notes

* **`Dataset` ends with a 0 sentinel**: `9,17,71,52,55,…,,0`. The loop
  `mov cl,byte [rsi+r15]` / `cmp rcx,0` stops on it, so the chart length is data,
  not a constant.
* That `cmp rcx,0` compares the **whole 64-bit** `RCX` while only `cl` was just
  loaded. It works only because every value that ever lands in `RCX` here is
  below 256 (`COLS-1`, `MSGLEN`, a dataset byte), so bits 8 and up are always
  zero: `WrtHB`/`WrtLn` push `RCX` on entry and pop it back, and the popped
  copy still has a clear high half. The moment one of those counts exceeded
  255 the compare would never see the 0 sentinel and the loop would run off the
  end of `Dataset`. This is a hidden invariant, not a design.
* `HBARCHR` is 196, the IBM code page 850 box-drawing dash. On a terminal without
  that encoding the bars look like garbage even though the bytes are correct;
  change the equate to `'-'` (45) to make the chart portable.
* `WrtLn` computes the row offset with the same 8-bit `mul ah` trick as `Ruler`;
  the caption's column is `(COLS - MSGLEN) / 2` via `sub`/`shr`.
* `_start` does `and rsp,-16` after `push rbp`, and exits with
  `sys_exit(60,0)`, so the status is 0.
* `TenDigits` and `DigitCount` in `.data` are leftovers — nothing reads them; the
  ruler comes from `RulerString`.

## Build and run

```bash
cmake --build build --target ch11_vidbuff1
./build/bin/ch11_vidbuff1/vidbuff1
```

A cleared terminal with a ruler, fourteen bars of varying length and a
caption. Captured to a file: 12 bytes of escape sequence, then 2025 bytes of
screen buffer.
