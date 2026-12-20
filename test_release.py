"""Exercise signing, publication and fetching in a disposable local repository."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import tarfile

from prepare import prepare


sdk = Path(sys.argv[1]).resolve()
version = sys.argv[2]


def spam(*args):
    return json.loads(subprocess.check_output([sdk / "build/bin/spam", *args, "--json"]))


with tempfile.TemporaryDirectory(dir="build") as tmp:
    d = Path(tmp).resolve()
    key = d / "publisher"
    spam("key", "generate", key)
    pairs = []
    for label in ("first", "second"):
        out = d / label
        prepare(version, sdk, out)
        name = f"slophello-{version}"
        with tarfile.open(out / "recipe/sources" / f"{name}.tar.gz") as tar:
            assert tar.getnames() == [name, f"{name}/LICENSE", f"{name}/slophello.c"]
            assert tar.getmembers()[0].isdir()
            for path in ("LICENSE", "slophello.c"):
                assert tar.extractfile(f"{name}/{path}").read() == Path(path).read_bytes()
        opts = ["--output", out, "--sign-key", key]
        binary = Path(spam("package", out / "tree", *opts)["package"])
        recipe = Path(spam("package", out / "recipe", "--recipe", *opts)["recipe"])
        pairs.append((binary.read_bytes(), recipe.read_bytes()))
    assert pairs[0] == pairs[1]
    repo = d / "repo"
    expires = (datetime.now(timezone.utc) + timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
    create, publish = [], []
    for role in ("root", "targets", "snapshot", "timestamp"):
        spam("key", "generate", d / role)
        opts = ["--signing-key", d / role, "--expires", f"{role}={expires}"]
        create.extend(["--role-key", f"{role}={d / role}.pub", *opts])
        if role != "root":
            publish.extend(opts)
    digest = spam("repo", "create", repo, "--name", "dev", *create)["root_sha256"]
    spam("repo", "publish", repo, binary, recipe, "--root-sha256", digest,
         "--publisher-key", d / "publisher.pub", *publish)
    state = ["--root", d / "state"]
    spam("repo", "add", "dev", repo, "--root-sha256", digest, *state)
    spec = f"slophello@{version}"
    fetched = spam("fetch-recipe", spec, "--output", d, *state)
    assert Path(fetched["path"]).read_bytes() == recipe.read_bytes()
    spam("install", "--binary", spec, *state)
    spam("verify", "slophello", *state)
    print("PASS: reproducible signed pair, publication, recipe fetch and binary install")
