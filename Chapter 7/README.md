# Chapter 7 — The debugger sandboxes

Two files that are not really programs: they have no output, no exit path and no
purpose other than to be single-stepped in `gdb`. CMake assembles them as
objects and never links them.

## Files

| File | What it shows | CMake target | Test |
| --- | --- | --- | --- |
| [`kangaroo/kangaroo.asm`](kangaroo/kangaroo.md) | In-place text conversion: `add byte [rbx],32` over eight characters of `KANGAROO`, turning them into lowercase `kangaroo` directly inside `.data` | `ch07_kangaroo` | assemble only |
| [`newsandbox/newsandbox.asm`](newsandbox/newsandbox.md) | An empty `main` between two `nop` markers, ready for experiments | `ch07_newsandbox` | assemble only |

## Notes

* `kangaroo` proves that `.data` is writable at run time: the eight bytes in the
  ELF's data segment are patched in place, no copy is made.
* Both files end immediately after a `nop` with no `ret`, so executing them to
  completion would run off the end of `main` into whatever bytes the linker
  placed next. They are meant to be stopped at the second `nop` in the debugger.
* The book's errata has a page-204 note about `DIV` and a dirty `RDX`/`EDX`/`DX`
  that applies to experiments written in this sandbox; see
  [`docs/errata.md`](../docs/errata.md).

## Building just this chapter

```bash
cmake --build build --target ch07_kangaroo ch07_newsandbox
```
