"""Materialize raw Git tree entries for an independent commit review."""

import os
import subprocess
import sys
from pathlib import Path


def materialize(tree, directory):
    git = ("git", "--no-replace-objects")
    entries = subprocess.check_output((*git, "ls-tree", "-rz", "--full-tree", tree))
    for entry in entries.split(b"\0")[:-1]:
        metadata, name = entry.split(b"\t", 1)
        mode, _, object_id = metadata.decode("ascii").split()
        path = directory / os.fsdecode(name)
        path.parent.mkdir(parents=True, exist_ok=True)

        if mode == "160000":
            path.mkdir()
            print(f"{object_id} {os.fsdecode(name)!r}")
            continue

        blob = (*git, "cat-file", "blob", object_id)
        if mode == "120000":
            path.symlink_to(os.fsdecode(subprocess.check_output(blob)))
        else:
            with path.open("xb") as output:
                subprocess.run(blob, stdout=output, check=True)
            path.chmod(0o755 if mode == "100755" else 0o644)


if __name__ == "__main__":
    materialize(sys.argv[1], Path(sys.argv[2]))
