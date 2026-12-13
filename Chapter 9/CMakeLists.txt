# Chapter 9 -- conversion of binary values to hex text, and the XLAT demo.
asm_libc_program(ch09_hexdump1gcc
  SOURCES      hexdump1gcc/hexdump1gcc.asm
  OUTPUT_NAME  hexdump1gcc)

asm_libc_program(ch09_xlat1gcc
  SOURCES      xlat1gcc/xlat1gcc.asm
  OUTPUT_NAME  xlat1gcc)
