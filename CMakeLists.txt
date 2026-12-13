cmake_minimum_required(VERSION 3.20)

project(x64AssemblyLanguageStepByStep
        DESCRIPTION "Companion code for x64 Assembly Language Step-by-Step, 4th Edition"
        LANGUAGES C ASM_NASM)

# The book's programs are x86-64 Linux executables: ELF objects, `syscall`
# instruction numbers 0/1/2/60 and glibc. There is no Windows or macOS port,
# so the build is Linux-only by design.
if(NOT CMAKE_SYSTEM_NAME STREQUAL "Linux")
  message(WARNING
    "This companion code targets x86-64 Linux only (ELF + Linux syscalls + glibc).\n"
    "No targets were generated for ${CMAKE_SYSTEM_NAME}.")
  return()
endif()

if(NOT CMAKE_SYSTEM_PROCESSOR MATCHES "^(x86_64|AMD64|amd64)$")
  message(FATAL_ERROR "x86-64 required, detected ${CMAKE_SYSTEM_PROCESSOR}")
endif()

enable_testing()

# NASM 2.x style debug info: -g -F dwarf. This must be a plain string, because
# CMake substitutes CMAKE_ASM_NASM_FLAGS into the command line verbatim; a list
# would be rendered with ';' and split into separate shell commands.
set(CMAKE_ASM_NASM_FLAGS "${CMAKE_ASM_NASM_FLAGS} -g -F dwarf")

include(cmake/AsmTargets.cmake)

foreach(chapter "Chapter 5" "Chapter 6" "Chapter 7" "Chapter 8"
                "Chapter 9" "Chapter 10" "Chapter 11" "Chapter 12")
  add_subdirectory("${chapter}")
endforeach()

# ---------------------------------------------------------------- testing ---
find_package(Python3 REQUIRED COMPONENTS Interpreter)

execute_process(
  COMMAND "${Python3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/tests/run_companion_tests.py" --list
  OUTPUT_VARIABLE _test_cases
  OUTPUT_STRIP_TRAILING_WHITESPACE
  RESULT_VARIABLE _test_list_result)
if(NOT _test_list_result EQUAL 0)
  message(FATAL_ERROR "Unable to enumerate the test cases")
endif()

string(REPLACE "\n" ";" _test_cases "${_test_cases}")
foreach(_case IN LISTS _test_cases)
  if(_case STREQUAL "")
    continue()
  endif()
  add_test(NAME ${_case}
           COMMAND "${Python3_EXECUTABLE}"
                   "${CMAKE_CURRENT_SOURCE_DIR}/tests/run_companion_tests.py"
                   --build-dir "${CMAKE_BINARY_DIR}" --case ${_case})
endforeach()
