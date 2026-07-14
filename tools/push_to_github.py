#!/usr/bin/env python3
"""Push the current (or given) branch to GitHub using a PAT stored in .env.

Fallback path: the harness's own GitHub App connection doesn't have write
access, so this pushes straight to github.com with a personal access token
instead. Remove this once the harness connection is fixed.
"""
import argparse
import pathlib
import subprocess

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
ENV_PATH = REPO_ROOT / ".env"
GITHUB_OWNER = "rosysiddiqui22-droid"
GITHUB_REPO = "agentic"


def load_env_var(key: str) -> str:
    if not ENV_PATH.exists():
        raise SystemExit(f"{ENV_PATH} not found")
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        if k.strip() == key:
            return v.strip()
    raise SystemExit(f"{key} not set in {ENV_PATH}")


def current_branch() -> str:
    return subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", default=None, help="Branch to push (defaults to current branch)")
    parser.add_argument("--force", action="store_true", help="Force-with-lease (e.g. after amending a commit)")
    args = parser.parse_args()

    token = load_env_var("GITHUB_PUSH_TOKEN")
    branch = args.branch or current_branch()
    url = f"https://{token}@github.com/{GITHUB_OWNER}/{GITHUB_REPO}.git"

    cmd = ["git", "push", url, f"{branch}:{branch}"]
    if args.force:
        cmd.insert(2, "--force-with-lease")

    result = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True)
    print(result.stdout.replace(token, "***"))
    print(result.stderr.replace(token, "***"))
    if result.returncode != 0:
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
