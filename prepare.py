"""Prepare unsigned inputs for SPAM. Run from the slophello checkout."""
import gzip
import hashlib
import io
from pathlib import Path
import re
import shutil
import sys
import tarfile


def prepare(version, sdk, out):
    part = r"(?:0|[1-9][0-9]{0,8})"
    if not re.fullmatch(fr"{part}\.{part}\.{part}", version):
        raise ValueError("expected MAJOR.MINOR.PATCH")
    name = f"slophello-{version}"
    recipe = out / "recipe"
    tree = out / "tree"
    (recipe / "sources").mkdir(parents=True)
    (tree / "payload/bin").mkdir(parents=True)
    shutil.copyfile(sdk / "build/bin/slophello", tree / "payload/bin/slophello")
    (tree / "payload/bin/slophello").chmod(0o755)
    src = recipe / "sources" / f"{name}.tar.gz"
    with src.open("xb") as file, gzip.GzipFile(filename="", fileobj=file, mode="wb", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            directory = tarfile.TarInfo(name)
            directory.type = tarfile.DIRTYPE
            directory.mode = 0o755
            tar.addfile(directory)
            for path in ("LICENSE", "slophello.c"):
                data = Path(path).read_bytes()
                member = tarfile.TarInfo(f"{name}/{path}")
                member.size = len(data)
                tar.addfile(member, io.BytesIO(data))
    template = (sdk / "spam/recipes/slophello/build.sh").read_text()
    if template.count("/build/src/slophello-0.1.0") != 1:
        raise ValueError("review the SDK build script before changing versions")
    (recipe / "build.sh").write_text(template.replace("/build/src/slophello-0.1.0", f"/build/src/{name}"))
    manifest = f'''[package]
name = "slophello"
version = "{version}"
description = "The first Slopinux program"
license = "MIT"
maintainer = "Slopinux"
architecture = ["x86_64"]
[dependencies]
runtime = []
build = ["slopcc"]
optional = []
'''
    (tree / "package.toml").write_text(manifest)
    (recipe / "package.toml").write_text(manifest + f'''
[source]
file = "{src.name}"
sha256 = "{hashlib.sha256(src.read_bytes()).hexdigest()}"
[build]
script = "./build.sh"
''')


if __name__ == "__main__":
    prepare(sys.argv[1], Path("build/sdk"), Path("build/input"))
