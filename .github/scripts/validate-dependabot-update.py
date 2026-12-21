"""Allow only pinned dependency changes in an authenticated Dependabot PR."""

import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args]).decode()


def allowed(path, old, new):
    docker = re.fullmatch(r"(8\.[3-6])/Dockerfile", path)
    if docker:
        minor = re.escape(docker[1])
        patterns = [
            rf"FROM php:({minor}\.\d+)-fpm@sha256:([a-f0-9]{{64}})",
            r"FROM composer:(2\.\d+\.\d+)@sha256:([a-f0-9]{64}) AS composer",
        ]
    elif path in (".github/workflows/publish.yaml", ".github/workflows/auto-merge-dependabot.yaml"):
        patterns = [r"( +uses: [\w-]+/[\w-]+)@([a-f0-9]{40}) # v(\d+\.\d+\.\d+)"]
    else:
        return False

    for pattern in patterns:
        before = re.fullmatch(pattern, old)
        after = re.fullmatch(pattern, new)
        if not before or not after or before[2] == after[2]:
            continue
        if not docker and before[1] != after[1]:
            continue
        index = 1 if docker else 3
        previous = tuple(map(int, before[index].split(".")))
        updated = tuple(map(int, after[index].split(".")))
        return previous[0] == updated[0] and previous <= updated
    return False


def validate(base, head):
    files = git("diff", "--no-renames", "--name-only", "-z", base, head).split("\0")[:-1]
    if not files or git("diff", "--summary", base, head):
        sys.exit("Expected existing files with unchanged modes.")

    for path in files:
        old = git("show", f"{base}:{path}").split("\n")
        new = git("show", f"{head}:{path}").split("\n")
        if len(old) != len(new):
            sys.exit(f"Unexpected line count change in {path}")
        for a, b in zip(old, new):
            if a != b and not allowed(path, a, b):
                sys.exit(f"Unexpected dependency change in {path}")

    print(f"Validated dependency updates in {len(files)} files.")


if __name__ == "__main__":
    validate(*sys.argv[1:])
