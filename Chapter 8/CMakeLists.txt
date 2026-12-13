# Chapter 8 -- syscall-only eatsyscall (second copy) plus the two uppercasers.
asm_freestanding_program(ch08_eastsyscall
  SOURCES      eastsyscall/eatsyscall.asm
  OUTPUT_NAME  eatsyscall)

asm_libc_program(ch08_uppercaser1gcc
  SOURCES      uppercaser1gcc/uppercaser1gcc.asm
  OUTPUT_NAME  uppercaser1gcc)

asm_libc_program(ch08_uppercaser2gcc
  SOURCES      uppercaser2gcc/uppercaser2gcc.asm
  OUTPUT_NAME  uppercaser2gcc)
