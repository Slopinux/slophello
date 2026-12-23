"""Require that two workflows name the same container image and Arch package snapshot."""
from pathlib import Path
import re
import sys


def toolchain(text):
    found = {}
    for key in ("image", "ARCH_SNAPSHOT"):
        values = set(re.findall(rf"^ *{key}: *(\S+)", text, re.M))
        if len(values) != 1:
            raise ValueError(f"expected one {key}, found {sorted(values)}")
        found[key] = values.pop().strip("\"'")
    return found


if __name__ == "__main__":
    ours, sdk = (toolchain(Path(path).read_text()) for path in sys.argv[1:3])
    if ours != sdk:
        sys.exit(f"different build environment: here {ours}, SDK {sdk}")
    print("PASS: same build environment as the SDK's CI:", ours)
