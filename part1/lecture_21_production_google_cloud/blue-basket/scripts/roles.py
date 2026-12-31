"""Which roles do we need? A letter for the administrator: python -m scripts.roles"""

from pathlib import Path

RUN = [  # what we find in our own files, role, the reason
    ("google.adk", "roles/aiplatform.user", "ask the model"),
    ("DATABASE", "roles/secretmanager.secretAccessor", "open one secret: desk-database, only this one"),
    ("DATABASE", "roles/cloudsql.client", "talk to the database"),
    ("print(", "roles/logging.logWriter", "write logs"),
]
BUILD = [
    ("roles/storage.objectViewer", "fetch our files"),
    ("roles/artifactregistry.writer", "put the box on the shelf"),
    ("roles/logging.logWriter", "write logs"),
]
PERSON = [
    ("roles/cloudbuild.builds.editor", "start a build"),
    ("roles/run.developer", "bring out a new release"),
    ("roles/iam.serviceAccountUser", "use the two accounts above, only these two"),
    ("roles/artifactregistry.reader", "see the boxes on the shelf"),
    ("roles/logging.viewer", "read the logs"),
]


def needed() -> list[tuple[str, str]]:
    code = "".join(p.read_text() for d in ("agents", "common", "server") for p in Path(d).rglob("*.py"))
    return [(role, why) for word, role, why in RUN if word in code]


if __name__ == "__main__":
    for title, rows in (
        ("The agent itself: desk-run", needed()),
        ("The build: desk-build", BUILD),
        ("The team that releases: a group, not a person", PERSON),
    ):
        print(title)
        for role, why in rows:
            print(f"   {role:<40}{why}")
    print("Not needed: Owner, Editor, and the default account of the project.")
