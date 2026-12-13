# Chapter 12 -- calling glibc from assembly: printf/scanf/fgets, rand, time
# and FILE based file I/O (textfile + linlib).
asm_libc_program(ch12_answer    SOURCES answer/answer.asm         OUTPUT_NAME answer)
asm_libc_program(ch12_charsin   SOURCES charsin/charsin.asm       OUTPUT_NAME charsin)
asm_libc_program(ch12_eatlibc   SOURCES eatlibc/eatlibc.asm       OUTPUT_NAME eatlibc)
asm_libc_program(ch12_fgetstest SOURCES fgetstest/fgetstest.asm   OUTPUT_NAME fgetstest)
asm_libc_program(ch12_randtest  SOURCES randtest/randtest.asm     OUTPUT_NAME randtest)
asm_libc_program(ch12_showargs3 SOURCES showargs3/showargs3.asm   OUTPUT_NAME showargs3)
asm_libc_program(ch12_textfile  SOURCES textfile/textfile.asm
                                        textfile/linlib.asm       OUTPUT_NAME textfile)
asm_libc_program(ch12_timetest  SOURCES timetest/timetest.asm     OUTPUT_NAME timetest)
