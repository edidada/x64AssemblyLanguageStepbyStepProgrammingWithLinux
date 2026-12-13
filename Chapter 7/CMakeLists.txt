# Chapter 7 -- debugger sandboxes. Neither file has a real entry/exit path
# (both are meant to be stepped through in gdb), so they are only assembled.
asm_object(ch07_kangaroo  SOURCES kangaroo/kangaroo.asm)
asm_object(ch07_newsandbox SOURCES newsandbox/newsandbox.asm)
