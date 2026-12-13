#!/usr/bin/env python3
"""Black-box tests for the x64 Assembly Language Step-by-Step companion code.

Each case runs one freshly built binary inside its own scratch directory and
checks the exact stdout/stderr bytes, the exit status and any file the program
is expected to create.  Nothing here inspects assembly internals: the point is
that every program in the book still does what it did when the book shipped.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ESC = b"\x1b"
TERM_CLEAR = ESC + b"[2J"
VIDEO_PREFIX = TERM_CLEAR + ESC + b"[01;01H"      # 12 bytes

# "Hello, World!\n" is 14 bytes; hexdump1 dumps one byte past the block, and
# hexdump2/hexdump3 pad the line out to 16 bytes / 16 printable characters.
HELLO = b"Hello, World!\n"
HELLO_DUMP1 = b" 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00\n"
HELLO_DUMP_FULL = (b" 48 65 6C 6C 6F 2C 20 57 6F 72 6C 64 21 0A 00 00 "
                   b"|Hello, World!...|\n")

# eatmacro and eattermgcc centre "Eat At Joe's!" (13 chars) on row 12, so the
# column is (80 - 13) / 2 = 33, then the cursor moves to 1,23 for the prompt.
TERM_SCREEN = (TERM_CLEAR
               + ESC + b"[12;33H" + b"Eat At Joe's!"
               + ESC + b"[23;01H" + b"Press Enter: ")

CASES = [
    {
        # eat1 writes 13 bytes and never asks libc for a newline.
        "name": "ch05-eat1",
        "target": "ch05_eat1",
        "stdout": b"Eat at Joe's!",
    },
    {
        "name": "ch05-eatsyscall",
        "target": "ch05_eatsyscall",
        "stdout": b"Eat at Joe's!\n",
    },
    {
        "name": "ch06-eatsyscallgcc",
        "target": "ch06_eatsyscallgcc",
        "stdout": b"Eat at Joe's!\n",
    },
    {
        "name": "ch08-eastsyscall",
        "target": "ch08_eastsyscall",
        "stdout": b"Eat at Joe's!\n",
    },
    {
        "name": "ch08-uppercaser1gcc",
        "target": "ch08_uppercaser1gcc",
        "stdin": b"Hello, World!\n9z\n",
        "stdout": b"HELLO, WORLD!\n9Z\n",
    },
    {
        "name": "ch08-uppercaser2gcc",
        "target": "ch08_uppercaser2gcc",
        "stdin": b"The Quick Brown Fox\r\n0123 abc xyz\n",
        "stdout": b"THE QUICK BROWN FOX\r\n0123 ABC XYZ\n",
    },
    {
        "name": "ch09-hexdump1gcc",
        "target": "ch09_hexdump1gcc",
        "stdin": HELLO,
        "stdout": HELLO_DUMP1,
    },
    {
        "name": "ch09-xlat1gcc",
        "target": "ch09_xlat1gcc",
        "stdin": b"Hello\n",
        "stdout": b"HELLO\n",
        "stderr": b"Processing...\n...done!\n",
        "exit": "any",
    },
    {
        "name": "ch10-eatmacro",
        "target": "ch10_eatmacro",
        "stdout": TERM_SCREEN,
    },
    {
        "name": "ch10-eattermgcc",
        "target": "ch10_eattermgcc",
        "stdout": TERM_SCREEN,
    },
    {
        "name": "ch10-hexdump2gcc",
        "target": "ch10_hexdump2gcc",
        "stdin": HELLO,
        "stdout": HELLO_DUMP_FULL,
        "exit": "any",
    },
    {
        "name": "ch10-hexdump3",
        "target": "ch10_hexdump3",
        "stdin": HELLO,
        "stdout": HELLO_DUMP_FULL,
    },
    {
        "name": "ch10-hexdump3gcc",
        "target": "ch10_hexdump3gcc",
        "stdin": HELLO,
        "stdout": HELLO_DUMP_FULL,
        "exit": "any",
    },
    {
        "name": "ch10-newlinestest",
        "target": "ch10_newlinestest",
        "stdout": b"\n" * 7,
    },
    {
        "name": "ch11-showargs1gcc",
        "target": "ch11_showargs1gcc",
        "args": ["one", "two"],
        "stdout_contains": [b"one\n", b"two\n"],
        "stdout_lines": 3,
        "exit": "any",
    },
    {
        "name": "ch11-showargs2",
        "target": "ch11_showargs2",
        "args": ["one", "two"],
        "stdout_contains": [b"one\n", b"two\n"],
        "stdout_lines": 3,
    },
    {
        "name": "ch11-showchargcc",
        "target": "ch11_showchargcc",
        "stdout_startswith": VIDEO_PREFIX,
        "stdout_length": len(VIDEO_PREFIX) + 81 * 25,
        "stdout_contains": [b"12345678901234567890123456789012", b"!\"#$%&'()*+,-."],
    },
    {
        "name": "ch11-vidbuff1",
        "target": "ch11_vidbuff1",
        "stdout_startswith": VIDEO_PREFIX,
        "stdout_length": len(VIDEO_PREFIX) + 81 * 25,
        "stdout_contains": [b"Data current as of 5/13/2023"],
    },
    {
        "name": "ch12-answer",
        "target": "ch12_answer",
        "stdout": b"The answer is 42 ... or is it 43? No! It's 0x2a!\n",
        "exit": "any",
    },
    {
        "name": "ch12-charsin",
        "target": "ch12_charsin",
        "stdin": b"hello\n123\n",
        "stdout_contains": [b"Enter string data, followed by Enter: ",
                            b"The string you entered was: hello\n",
                            b"Enter an integer value, followed by Enter: ",
                            b"The integer value you entered was:   123\n"],
        "exit": "any",
    },
    {
        # eatlibc leaves through sys_exit after puts(), so libc never flushes
        # its buffer when stdout is a pipe: run it unbuffered.
        "name": "ch12-eatlibc",
        "target": "ch12_eatlibc",
        "wrapper": ["stdbuf", "-o0"],
        "stdout": b"Eat at Joe's!\n",
    },
    {
        "name": "ch12-fgetstest",
        "target": "ch12_fgetstest",
        "stdin": b"hi\n",
        "stdout": b"You just entered: hi\n.",
        "exit": "any",
    },
    {
        # The source string really does say "numbners".
        "name": "ch12-randtest",
        "target": "ch12_randtest",
        "stdout_contains": [b"Here is an array of 36 32-bit random numbners:",
                            b"Here is an array of 36 20-bit random numbners:",
                            b"Here is an array of 36 16-bit random numbners:",
                            b"Here is an array of 36 8-bit random numbners:",
                            b"Here is an array of 36 7-bit random numbners:",
                            b"Here is an array of 36 6-bit random numbners:",
                            b"Here is an array of 36 4-bit random numbners:"],
        "stdout_regex": [r"(?m)^[0-9A-Za-z@-]{70}$"],
        "exit": "any",
    },
    {
        "name": "ch12-showargs3",
        "target": "ch12_showargs3",
        "args": ["alpha", "beta"],
        "stdout_contains": [b"Argument 0: ", b"Argument 1: alpha\n",
                            b"Argument 2: beta\n"],
        "exit": "any",
    },
    {
        "name": "ch12-textfile-args",
        "target": "ch12_textfile",
        "args": ["3", "hello", "world"],
        "files": {
            "testeroo.txt": [
                b"Line # 1: hello world \n",
                b"Line # 2: hello world \n",
                b"Line # 3: hello world \n",
            ],
        },
        "exit": "any",
    },
    {
        "name": "ch12-textfile-help",
        "target": "ch12_textfile",
        "stdout_contains": [b"TEXTTEST: Generates a test file.",
                            b"lines to write to the file."],
        "exit": "any",
    },
    {
        # A numeric arg with no text args makes textfile generate a random line.
        "name": "ch12-textfile-random",
        "target": "ch12_textfile",
        "args": ["2"],
        "files_regex": {
            "testeroo.txt": [r"(?m)^Line # 1: [0-9A-Za-z@-]{64}$",
                             r"(?m)^Line # 2: [0-9A-Za-z@-]{64}$"],
        },
        "exit": "any",
    },
    {
        "name": "ch12-timetest",
        "target": "ch12_timetest",
        "stdin": b"\n",
        "stdout_contains": [b"Hey, what time is it?", b"Press enter after a few seconds: "],
        "stdout_regex": [r"The year is 20\d\d\.", r"A total of \d+ seconds"],
        "exit": "any",
    },
]


def case_names():
    return [case["name"] for case in CASES]


def find_binary(build_dir, target):
    directory = os.path.join(build_dir, "bin", target)
    if not os.path.isdir(directory):
        raise RuntimeError(f"no build output for target '{target}' in {directory}")
    entries = [os.path.join(directory, entry) for entry in sorted(os.listdir(directory))]
    executables = [p for p in entries if os.path.isfile(p) and os.access(p, os.X_OK)]
    if len(executables) != 1:
        raise RuntimeError(f"expected one executable in {directory}, found {executables}")
    return executables[0]


def check_stream(label, actual, case, failures):
    expected = case.get(label)
    if expected is not None and actual != expected:
        failures.append(f"{label} mismatch\n  expected: {expected!r}\n  actual:   {actual!r}")

    for needle in case.get(f"{label}_contains", []):
        if needle not in actual:
            failures.append(f"{label} does not contain {needle!r}\n  actual: {actual!r}")

    for pattern in case.get(f"{label}_regex", []):
        if not re.search(pattern.encode(), actual):
            failures.append(f"{label} does not match /{pattern}/\n  actual: {actual!r}")

    prefix = case.get(f"{label}_startswith")
    if prefix is not None and not actual.startswith(prefix):
        failures.append(f"{label} does not start with {prefix!r}\n  actual: {actual!r}")

    length = case.get(f"{label}_length")
    if length is not None and len(actual) != length:
        failures.append(f"{label} has {len(actual)} bytes, expected {length}")


def run_case(case, build_dir):
    binary = find_binary(build_dir, case["target"])
    command = list(case.get("wrapper", [])) + [binary] + list(case.get("args", []))
    workdir = tempfile.mkdtemp(prefix="asm-test-")
    failures = []
    try:
        proc = subprocess.run(command, cwd=workdir, input=case.get("stdin", b""),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=60)
        expected_code = case.get("exit", 0)
        if expected_code == "any":
            # Programs that return from main without setting eax inherit
            # whatever rax holds as their exit status. Only death by signal is
            # a real failure for those.
            if proc.returncode < 0:
                failures.append(f"killed by signal {-proc.returncode}"
                                f"\n  stderr: {proc.stderr!r}")
        elif proc.returncode != expected_code:
            failures.append(f"exit code {proc.returncode}, expected {expected_code}"
                            f"\n  stderr: {proc.stderr!r}")
        check_stream("stdout", proc.stdout, case, failures)
        check_stream("stderr", proc.stderr, case, failures)

        lines = case.get("stdout_lines")
        if lines is not None and len(proc.stdout.splitlines()) != lines:
            failures.append(f"stdout has {len(proc.stdout.splitlines())} lines, "
                            f"expected {lines}\n  actual: {proc.stdout!r}")

        wanted = {}
        for filename, needles in case.get("files", {}).items():
            wanted.setdefault(filename, {"needles": [], "patterns": []})["needles"] = needles
        for filename, patterns in case.get("files_regex", {}).items():
            wanted.setdefault(filename, {"needles": [], "patterns": []})["patterns"] = patterns

        for filename, checks in wanted.items():
            path = os.path.join(workdir, filename)
            if not os.path.isfile(path):
                failures.append(f"expected file {filename} was not created")
                continue
            with open(path, "rb") as handle:
                content = handle.read()
            for needle in checks["needles"]:
                if needle not in content:
                    failures.append(f"{filename} does not contain {needle!r}"
                                    f"\n  actual: {content!r}")
            for pattern in checks["patterns"]:
                if not re.search(pattern.encode(), content):
                    failures.append(f"{filename} does not match /{pattern}/"
                                    f"\n  actual: {content!r}")
    except subprocess.TimeoutExpired:
        failures.append("timed out after 60 s")
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    return failures


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-dir", help="CMake build directory")
    parser.add_argument("--case", help="run a single case by name")
    parser.add_argument("--list", action="store_true", help="print case names and exit")
    args = parser.parse_args(argv)

    if args.list:
        print("\n".join(case_names()))
        return 0

    if not args.build_dir:
        parser.error("--build-dir is required unless --list is used")

    selected = CASES
    if args.case:
        selected = [case for case in CASES if case["name"] == args.case]
        if not selected:
            print(f"unknown test case: {args.case}", file=sys.stderr)
            return 2

    failed = 0
    for case in selected:
        try:
            failures = run_case(case, args.build_dir)
        except Exception as exc:                      # noqa: BLE001 - report and go on
            failures = [str(exc)]
        if failures:
            failed += 1
            print(f"FAIL {case['name']}")
            for failure in failures:
                print(f"     {failure}")
        else:
            print(f"PASS {case['name']}")

    total = len(selected)
    print(f"\n{total - failed}/{total} cases passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
