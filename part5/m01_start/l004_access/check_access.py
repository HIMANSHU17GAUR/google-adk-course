"""Can I deploy? Asks Google Cloud before you try. Read-only."""
import google.auth
from google.auth.transport.requests import AuthorizedSession

APIS = {
    "run": "Cloud Run", "aiplatform": "Gemini and agents",
    "cloudbuild": "Cloud Build", "artifactregistry": "Images",
    "secretmanager": "Secrets", "logging": "Logs",
}
ACTIONS = {
    "Call Gemini": "aiplatform.endpoints.predict",
    "Deploy to Cloud Run": "run.services.create",
    "Read logs": "logging.logEntries.list",
    "Read secrets": "secretmanager.versions.access",
    "Switch on an API": "serviceusage.services.enable",
    "Give roles to others":
        "resourcemanager.projects.setIamPolicy",
}
SCOPE = ["https://www.googleapis.com/auth/cloud-platform"]
USAGE = "https://serviceusage.googleapis.com/v1/projects/"
PROJECTS = ("https://cloudresourcemanager.googleapis.com"
            "/v3/projects/")


def signed_in():
    who, project = google.auth.default(scopes=SCOPE)
    is_person = hasattr(who, "refresh_token")
    kind = "person" if is_person else "machine"
    return AuthorizedSession(who), project, kind


def api_states(web, project):
    names = [("names", f"projects/{project}/services/{a}"
              ".googleapis.com") for a in APIS]
    reply = web.get(f"{USAGE}{project}/services:batchGet",
                    params=names)
    reply.raise_for_status()
    on = {s["config"]["name"].split(".")[0]
          for s in reply.json()["services"]
          if s["state"] == "ENABLED"}
    return [api in on for api in APIS]


def my_permissions(web, project):
    question = {"permissions": list(ACTIONS.values())}
    url = f"{PROJECTS}{project}:testIamPermissions"
    reply = web.post(url, json=question)
    reply.raise_for_status()
    return set(reply.json().get("permissions", []))


def show(title, rows):
    print(f"\n{title}")
    for name, good in rows:
        print(f"  {'yes' if good else 'NO ':4} {name}")


if __name__ == "__main__":
    web, project, kind = signed_in()
    print(f"Signed in as a {kind}. Project: {bool(project)}")
    show("APIs switched on", zip(APIS.values(),
                                 api_states(web, project)))
    mine = my_permissions(web, project)
    show("What I may do",
         [(name, p in mine) for name, p in ACTIONS.items()])
