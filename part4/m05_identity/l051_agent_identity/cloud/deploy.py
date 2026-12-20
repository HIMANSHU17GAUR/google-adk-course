"""Deploy lesson 51's agent to Agent Runtime with its own
agent identity, and print that identity (masked).

    python deploy.py
"""
import agentplatform
from agentplatform import types
from agentplatform.frameworks import AdkApp

from common import LOCATION, STATE, masked, project
from common import secret_name
from identity_agent.agent import root_agent
from setup_cloud import bucket

AGENT_IDENTITY = types.IdentityType.AGENT_IDENTITY


def main():
    client = agentplatform.Client(
        project=project(), location=LOCATION,
        http_options=dict(api_version="v1beta1"))
    remote = client.runtimes.create(
        agent=AdkApp(agent=root_agent),
        config={
            "display_name": "course-agent-identity-demo",
            "identity_type": AGENT_IDENTITY,
            "requirements": [
                "google-cloud-agentplatform[adk]",
                "google-cloud-secret-manager"],
            "extra_packages": ["identity_agent"],
            "staging_bucket": f"gs://{bucket()}",
            "env_vars": {"SUPPLIER_SECRET": secret_name(),
                         "GOOGLE_CLOUD_LOCATION": "global"},
            "labels": {"course": "adk-part4"}})
    STATE.write_text(remote.api_resource.name)
    identity = remote.api_resource.spec.effective_identity
    print("engine:  ", masked(remote.api_resource.name))
    print("identity:", masked(f"principal://{identity}"))


if __name__ == "__main__":
    main()
