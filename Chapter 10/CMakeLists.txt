# Chapter 10 -- macros, separately assembled libraries and %INCLUDE libraries.

# Macro-based full screen output, linked freestanding with ld in the book.
asm_freestanding_program(ch10_eatmacro
  SOURCES      eatmacro/eatmacro.asm
  OUTPUT_NAME  eatmacro)

asm_libc_program(ch10_eattermgcc
  SOURCES      eattermgcc/eattermgcc.asm
  OUTPUT_NAME  eattermgcc)

asm_libc_program(ch10_hexdump2gcc
  SOURCES      hexdump2gcc/hexdump2gcc.asm
  OUTPUT_NAME  hexdump2gcc)

# hexdump3 links against the separately assembled textlib.asm (EXTERN/GLOBAL).
asm_freestanding_program(ch10_hexdump3
  SOURCES      hexdump3/hexdump3.asm
               textlib/textlib.asm
  OUTPUT_NAME  hexdump3)

# hexdump3gcc pulls the library in with %INCLUDE, so nasm needs -I.
asm_libc_program(ch10_hexdump3gcc
  SOURCES      hexdump3gcc/hexdump3gcc.asm
  INCLUDE_DIRS ${CMAKE_CURRENT_SOURCE_DIR}/textlibgcc
  OUTPUT_NAME  hexdump3gcc)

asm_libc_program(ch10_newlinestest
  SOURCES      newlines/newlinestest.asm
  OUTPUT_NAME  newlinestest)

# Library sources: assembled, linked into ch10_hexdump3 / used via %INCLUDE.
asm_object(ch10_textlib     SOURCES textlib/textlib.asm)
asm_object(ch10_textlibgcc  SOURCES textlibgcc/textlibgcc.asm)
