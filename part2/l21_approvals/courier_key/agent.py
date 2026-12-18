"""A node that asks the user for an API key before it runs."""
from fastapi.openapi.models import APIKey, APIKeyIn
from google.adk import Context, Event, Workflow
from google.adk.auth.auth_credential import (
    AuthCredential, AuthCredentialTypes)
from google.adk.auth.auth_tool import AuthConfig
from google.adk.workflow import node

courier_auth = AuthConfig(
    auth_scheme=APIKey(**{"in": APIKeyIn.header,
                          "name": "X-Api-Key"}),
    raw_auth_credential=AuthCredential(
        auth_type=AuthCredentialTypes.API_KEY,
        api_key="placeholder"),
    credential_key="courier_api_key",
)


@node(auth_config=courier_auth, rerun_on_resume=True)
def track(ctx: Context, node_input: str):
    cred = ctx.get_auth_response(courier_auth)
    key = cred.api_key if cred else ""
    # a real node would call the courier API with this key
    return {"parcel": node_input, "key_used": key[:3] + "***"}


def report(node_input: dict):
    parcel, key = node_input["parcel"], node_input["key_used"]
    return Event(message=f"{parcel}: in transit (key {key})")


root_agent = Workflow(
    name="courier_key",
    edges=[("START", track, report)],
)
