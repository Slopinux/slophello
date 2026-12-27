#!/usr/bin/env python3
"""What must not go wrong between a download and a release, in a copy of this checkout.

usage: makefile-test.py BUILD, where it makes a directory for its files and removes it

The copy pins an archive that is made here from the unpacked sdk/, which make has compared with
sdk.lock. So the test needs no download and no file in BUILD, which may be any directory.

- A release with another BUILD is refused before it writes anything: the audit would read that
  build and the package would get the program of build/, maybe an older one.
- An unpacked SDK is refused if sdk.lock has changed since, also if the file has its old time.
- A download that ends too early is not kept, so the next try works without a cleanup.
- All of `make check` but this test passes with another BUILD.
"""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[2]
BUILD = (ROOT / sys.argv[1]).resolve()
ENV = {name: value for name, value in os.environ.items()
       if name not in ("BUILD", "VERSION", "MAKEFLAGS", "MFLAGS", "MAKELEVEL", "MAKEOVERRIDES")}
# In the place of curl: the first time it writes a part and fails, then it copies the archive.
CURL = """#!/bin/sh
while [ "$1" != --output ]; do shift; done
if [ ! -e "$TRIED" ]; then
    touch "$TRIED"; head -c 1024 "$ARCHIVE" >"$2"; exit 18
fi
cp "$ARCHIVE" "$2"
"""
checks = 0


def check(ok, what):
    global checks
    checks += 1
    if not ok:
        sys.exit(f"makefile-test: FAIL: {what}")


def main(work):
    checkout, tools = work / "slophello", work / "tools"
    names = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], check=True, capture_output=True,
                           text=True).stdout.split("\0")[:-1]
    for name in names:
        (checkout / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, checkout / name)
    lock = checkout / "sdk.lock"
    url = lock.read_text().split()[1]
    archive = url.rpartition("/")[2]
    tools.mkdir()
    with tarfile.open(work / archive, "w:gz") as made:
        made.add(ROOT / "sdk", "sdk",
                 filter=lambda member: None if member.name == "sdk/.unpacked" else member)
    pinned = f"{hashlib.sha256((work / archive).read_bytes()).hexdigest()} {url}\n"
    lock.write_text(pinned)
    (tools / "curl").write_text(CURL)
    (tools / "curl").chmod(0o755)
    env = ENV | {"PATH": f"{tools}:{os.environ['PATH']}", "TRIED": str(work / "tried"),
                 "ARCHIVE": str(work / archive)}

    def make(*arguments):
        result = subprocess.run(["make", *arguments], cwd=checkout, env=env, text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        return result.returncode, result.stdout

    status, output = make("all")
    check(status != 0 and not (checkout / "build" / archive).exists(),
          f"a broken download was kept: {output}")
    status, output = make("all")
    check(status == 0, f"no second try after a broken download: {output}")

    program = checkout / "build/bin/slophello"
    before = program.read_bytes()
    status, output = make(f"BUILD={checkout}/build/alt", "CC=gcc -g", "VERSION=1.0.2", "release")
    check(status != 0 and "make release works only with" in output, f"another BUILD: {output}")
    check(program.read_bytes() == before, "the refused release changed build/")
    for made in ("alt", "release", "previous"):
        check(not (checkout / "build" / made).exists(), f"the refused release wrote build/{made}")

    status, output = make(f"BUILD={checkout}/build/alt", "CHECK_TARGETS=slophello-test", "check")
    check(status == 0 and "slophello-test: PASS" in output, f"make check with another BUILD: {output}")
    check(program.read_bytes() == before, "make check with another BUILD changed build/")

    times = lock.stat()
    lock.write_text("0" * 64 + pinned[64:])
    os.utime(lock, ns=(times.st_atime_ns, times.st_mtime_ns))
    status, output = make("all")
    check(status != 0 and "sdk/ is not what sdk.lock pins: run make clean" in output,
          f"the SDK of another sdk.lock was used: {output}")
    lock.write_text(pinned)
    status, output = make("clean")
    check(status == 0, output)


if __name__ == "__main__":
    (BUILD / "test").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BUILD / "test", prefix="makefile-") as directory:
        main(Path(directory))
    print(f"makefile-test: PASS ({checks} checks)")
