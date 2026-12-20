"""Why "I deleted the file" does not remove a leaked key, and
how a pre-commit hook stops the next one. Everything happens
in a throw-away git repository in a temporary folder.

    python git_history_demo.py
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAKE_KEY = "kp_test_" + "4f1c9a7e2b6d0835a1e9c4f7"


def git(repo, *args, show=True):
    r = subprocess.run(
        ["git", "-c", "user.name=learner",
         "-c", "user.email=learner@example.com", *args],
        cwd=repo, capture_output=True, text=True)
    if show:
        print(f"$ git {' '.join(args)}")
        for line in (r.stdout + r.stderr).splitlines()[:8]:
            print("   " + line)
    return r


def main():
    repo = Path(tempfile.mkdtemp())
    git(repo, "init", "-q", show=False)
    (repo / "agent.py").write_text('MODEL = "gemini"\n')
    (repo / ".env").write_text(f"SUPPLIER_KEY={FAKE_KEY}\n")
    print("1. a .env file is committed by mistake")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "first version")

    print("\n2. noticed: delete it, ignore it, commit again")
    (repo / ".env").unlink()
    (repo / ".gitignore").write_text(".env\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "remove .env")

    print("\n3. but the key is still in the history:")
    r = git(repo, "log", "-p", "-S", FAKE_KEY, "--format=%s",
            show=False)
    for line in r.stdout.splitlines():
        if line.strip() and not line.startswith(
                ("+", "-", "@", "index")) or FAKE_KEY in line:
            print("   " + line)

    print("\n4. a pre-commit hook blocks the next one")
    hook = repo / ".git/hooks/pre-commit"
    shutil.copy(HERE / "hooks/pre-commit", hook)
    shutil.copy(HERE / "find_keys.py", hook.parent)
    hook.chmod(0o755)
    (repo / "config.yaml").write_text(
        f"supplier_api_key: {FAKE_KEY}\n")
    git(repo, "add", "config.yaml")
    r = git(repo, "commit", "-q", "-m", "add config")
    print("   commit", "BLOCKED" if r.returncode else "made")
    shutil.rmtree(repo)


if __name__ == "__main__":
    os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
    main()
