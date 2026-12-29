"""Two programs, one database. Ana clicks twice, and each click lands on another server."""

import subprocess
import sys

SENTENCE = "I want a new one. Please open the case."


def main():
    talk = [sys.executable, "-m", "scripts.talk", "database", "ana"]
    subprocess.run([*talk, "Hello, I am Ana. It is about order 1042, the zip is broken."], check=True)
    servers = [subprocess.Popen([*talk, SENTENCE], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
               for _ in range(2)]
    for number, server in enumerate(servers, 1):
        lines = [line for line in server.communicate()[0].splitlines() if line.strip()]
        print(f"\nserver {number}:", lines[-1][:200])


if __name__ == "__main__":
    main()
