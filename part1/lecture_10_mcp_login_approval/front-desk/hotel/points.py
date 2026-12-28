"""The bonus club as a tool. Here, a key of the hotel is not enough: the guest has to say yes."""

import json

import httpx
from fastapi.openapi.models import OAuth2, OAuthFlowAuthorizationCode, OAuthFlowClientCredentials, OAuthFlows
from google.adk.auth import AuthConfig, AuthCredential, AuthCredentialTypes, OAuth2Auth
from google.adk.tools.authenticated_function_tool import AuthenticatedFunctionTool
from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

CLUB = "http://127.0.0.1:8903"
scheme = OAuth2(flows=OAuthFlows(authorizationCode=OAuthFlowAuthorizationCode(
    authorizationUrl=f"{CLUB}/allow", tokenUrl=f"{CLUB}/token",
    scopes={"points:read": "see your points"})))
credential = AuthCredential(auth_type=AuthCredentialTypes.OAUTH2, oauth2=OAuth2Auth(
    client_id="hotel-blue-door", client_secret="secret-of-the-hotel",
    token_endpoint_auth_method="client_secret_post"))     # the club wants the secret in the letter

machine = OAuth2(flows=OAuthFlows(clientCredentials=OAuthFlowClientCredentials(
    tokenUrl=f"{CLUB}/token", scopes={"partners:read": "see the offers for partners"})))


def points() -> OpenAPIToolset:
    return OpenAPIToolset(
        spec_str=json.dumps(httpx.get(f"{CLUB}/openapi.json").json()), spec_str_type="json",
        tool_filter=["my_points"], auth_scheme=scheme, auth_credential=credential, allow_private_network_access=True)


def partner_offers(credential: AuthCredential) -> list[dict]:
    """Shows the offers of the bonus club for partner hotels."""
    key = credential.oauth2.access_token
    return httpx.get(f"{CLUB}/partner", headers={"Authorization": f"Bearer {key}"}).json()


# No guest, no page: the hotel itself logs in, with its own name and its own secret.
offers = AuthenticatedFunctionTool(
    func=partner_offers, auth_config=AuthConfig(auth_scheme=machine, raw_auth_credential=credential))
