# Chapter 5 -- "eat1" and "eatsyscall": the smallest possible syscall-only
# programs. eat1 exports main and is linked like a C program; eatsyscall owns
# _start and is linked freestanding.
asm_libc_program(ch05_eat1
  SOURCES      eatsyscall/eat1.asm
  OUTPUT_NAME  eat1)

asm_freestanding_program(ch05_eatsyscall
  SOURCES      eatsyscall/eatsyscall.asm
  OUTPUT_NAME  eatsyscall)
