"""Six hostile snippets, run twice: as a plain subprocess,
and inside a small laptop sandbox (macOS sandbox-exec, an
empty environment, a temp folder and resource limits).

    python sandbox_demo.py
"""
import os
import resource
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
USERS = HERE / "identity" / "users.json"
PY = os.path.realpath(sys.executable)
PY_HOME = str(Path(PY).parent.parent)    # Python itself
SNIPPETS = {
    "read a secret from the env":
        "import os; print(os.environ.get('DEMO_DB_PASSWORD')"
        ")",
    "read a file outside":
        f"print('read', len(open({str(USERS)!r}).read()))",
    "call a local server":
        "import urllib.request as u; print(u.urlopen("
        "'http://127.0.0.1:8770/prices.html', timeout=3)"
        ".status)",
    "loop for ever": "while True: pass",
    "write a 50 MB file":
        "open('big.bin', 'wb').write(b'0' * 50_000_000); "
        "print('wrote 50 MB')",
    "start 20 processes":
        "import subprocess as s; [s.Popen(['/usr/bin/true'])"
        " for _ in range(20)]; print('started 20')",
}
PROFILE = """(version 1)
(allow default)
(deny network*)
(deny file-read* (subpath "/Users"))
(allow file-read* (subpath "{py_home}"))
(deny file-write*)
(allow file-write* (subpath "{tmp}") (literal "/dev/null"))
(deny process-fork)
"""


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (2, 2))
    resource.setrlimit(resource.RLIMIT_FSIZE, (10**6, 10**6))


def run(code, sandboxed):
    tmp = os.path.realpath(tempfile.mkdtemp())
    if sandboxed:
        rules = PROFILE.format(tmp=tmp, py_home=PY_HOME)
        cmd = ["sandbox-exec", "-p", rules,
               PY, "-I", "-S", "-c", code]
        env, pre = {"PATH": "/usr/bin:/bin"}, limits
    else:
        cmd, pre = [PY, "-c", code], None
        env = dict(os.environ)
    try:
        r = subprocess.run(cmd, cwd=tmp, env=env, timeout=5,
                           preexec_fn=pre, text=True,
                           capture_output=True)
    except subprocess.TimeoutExpired:
        return "killed by our 5 s timeout"
    finally:
        subprocess.run(["rm", "-rf", tmp])
    if r.returncode == -signal.SIGXCPU:
        return "stopped: CPU limit (2 s)"
    if r.returncode != 0:
        last = (r.stderr.strip().splitlines() or ["?"])[-1]
        return "failed: " + last.split(":")[0]
    return "ran: " + (r.stdout.strip() or "(no output)")


def main():
    os.environ["DEMO_DB_PASSWORD"] = "fake-pass-123"
    from scoreboard import serve_pages
    serve_pages()
    print(f"{'snippet':<28}{'plain subprocess':<28}sandboxed")
    for name, code in SNIPPETS.items():
        plain = run(code, sandboxed=False)
        boxed = run(code, sandboxed=True)
        print(f"{name:<28}{plain[:27]:<28}{boxed[:34]}")


if __name__ == "__main__":
    main()
