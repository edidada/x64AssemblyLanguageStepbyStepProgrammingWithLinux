# Chapter 11 -- string instructions, command line arguments and screen buffers.

# movsbdemogcc is a debugging exercise: it ends with a `nop` and no ret, so a
# real run falls off the end of main and dies on whatever bytes follow. It is
# assembled and inspected in gdb, not executed.
asm_object(ch11_movsbdemogcc  SOURCES movsbdemogcc/movsbdemogcc.asm)

asm_libc_program(ch11_showargs1gcc
  SOURCES      showargs1gcc/showargs1gcc.asm
  OUTPUT_NAME  showargs1gcc)

asm_freestanding_program(ch11_showargs2
  SOURCES      showargs2/showargs2.asm
  OUTPUT_NAME  showargs2)

asm_libc_program(ch11_showchargcc
  SOURCES      showchargcc/showchargcc.asm
  OUTPUT_NAME  showchargcc)

asm_freestanding_program(ch11_vidbuff1
  SOURCES      vidbuff1/vidbuff1.asm
  OUTPUT_NAME  vidbuff1)
