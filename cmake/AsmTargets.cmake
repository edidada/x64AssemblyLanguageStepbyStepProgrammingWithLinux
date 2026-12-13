# Build helpers for the book's NASM sources.
#
# The companion code uses two link flavours:
#
#   asm_freestanding_program()  the program owns _start and talks to the kernel
#                               through `syscall` only; the book builds these
#                               with `ld`, here with `gcc -nostdlib -static`.
#   asm_libc_program()          the program exports main and calls glibc; the
#                               book builds these with `gcc ... -no-pie`
#                               (-no-pie matters: the sources address data
#                               symbols absolutely, e.g. `mov rdx,[stdin]`).
#   asm_object()                assembly-only sources: libraries that are linked
#                               into another program, and the Chapter 7
#                               debugger sandboxes that have no proper exit path.

function(_asm_target_common target)
  set_target_properties(${target} PROPERTIES
    LINKER_LANGUAGE C
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_BINARY_DIR}/bin/${target}")
endfunction()

function(_asm_apply_includes target)
  foreach(_dir IN LISTS ARGN)
    target_compile_options(${target} PRIVATE "-I${_dir}")
  endforeach()
endfunction()

function(asm_freestanding_program target)
  cmake_parse_arguments(ARG "" "OUTPUT_NAME" "SOURCES;INCLUDE_DIRS" ${ARGN})
  add_executable(${target} ${ARG_SOURCES})
  _asm_target_common(${target})
  _asm_apply_includes(${target} ${ARG_INCLUDE_DIRS})
  target_link_options(${target} PRIVATE -nostdlib -static -no-pie)
  if(ARG_OUTPUT_NAME)
    set_target_properties(${target} PROPERTIES OUTPUT_NAME "${ARG_OUTPUT_NAME}")
  endif()
endfunction()

function(asm_libc_program target)
  cmake_parse_arguments(ARG "" "OUTPUT_NAME" "SOURCES;INCLUDE_DIRS" ${ARGN})
  add_executable(${target} ${ARG_SOURCES})
  _asm_target_common(${target})
  _asm_apply_includes(${target} ${ARG_INCLUDE_DIRS})
  target_link_options(${target} PRIVATE -no-pie)
  if(ARG_OUTPUT_NAME)
    set_target_properties(${target} PROPERTIES OUTPUT_NAME "${ARG_OUTPUT_NAME}")
  endif()
endfunction()

function(asm_object target)
  cmake_parse_arguments(ARG "" "OUTPUT_NAME" "SOURCES;INCLUDE_DIRS" ${ARGN})
  add_library(${target} OBJECT ${ARG_SOURCES})
  _asm_apply_includes(${target} ${ARG_INCLUDE_DIRS})
endfunction()
