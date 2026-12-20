"""One-time setup for lesson 51: a staging bucket for the
deployment, and one made-up secret for the agent to read.

    python setup_cloud.py
"""
import secrets
import subprocess

from common import HERE, LOCATION, SECRET_ID, masked, project

BUCKET_FILE = HERE / ".bucket"


def run(*args, stdin=None):
    r = subprocess.run(["gcloud", *args, f"--project={project()}"],
                       input=stdin, capture_output=True, text=True)
    return r.returncode, masked(r.stdout + r.stderr).strip()


def bucket():
    if not BUCKET_FILE.exists():
        name = f"course-adk-p4-staging-{secrets.token_hex(3)}"
        code, out = run("storage", "buckets", "create",
                        f"gs://{name}", f"--location={LOCATION}",
                        "--uniform-bucket-level-access")
        print("bucket:", "created" if code == 0 else out[-200:])
        if code == 0:
            BUCKET_FILE.write_text(name)
    return BUCKET_FILE.read_text().strip()


def secret():
    code, out = run("secrets", "describe", SECRET_ID)
    if code == 0:
        print(f"secret {SECRET_ID}: exists")
        return
    run("secrets", "create", SECRET_ID,
        "--replication-policy=automatic",
        "--labels=course=adk-part4")
    code, out = run("secrets", "versions", "add", SECRET_ID,
                    "--data-file=-", stdin="kpd-demo-key-7731")
    print(f"secret {SECRET_ID}:",
          "created" if code == 0 else out[-200:])


if __name__ == "__main__":
    bucket()
    secret()
