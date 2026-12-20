"""A tool that calls the supplier's portal AS THE USER, with
a token the user granted through OAuth 2.0. ADK runs the
flow: it asks the app to get the user's consent, swaps the
code for tokens, stores them, and refreshes them."""
import httpx
from fastapi.openapi.models import (
    OAuth2, OAuthFlowAuthorizationCode, OAuthFlows)
from google.adk.auth.auth_credential import (
    AuthCredential, AuthCredentialTypes, OAuth2Auth)
from google.adk.auth.auth_tool import AuthConfig
from google.adk.tools.authenticated_function_tool import (
    AuthenticatedFunctionTool)

from oauth import portal

REDIRECT = portal.REDIRECTS[0]

scheme = OAuth2(flows=OAuthFlows(
    authorizationCode=OAuthFlowAuthorizationCode(
        authorizationUrl=f"{portal.URL}/authorize",
        tokenUrl=f"{portal.URL}/token",
        scopes={"orders.read": "See your purchase orders"})))


def credential():
    """Who our app is, to the portal (not who the user is)."""
    return AuthCredential(
        auth_type=AuthCredentialTypes.OAUTH2,
        oauth2=OAuth2Auth(
            client_id=portal.CLIENT_ID,
            client_secret=portal.client_secret(),
            redirect_uri=REDIRECT,
            code_challenge_method="S256"))    # PKCE


def supplier_orders(credential: AuthCredential) -> dict:
    """List the user's open purchase orders on the KitchenPro
    supplier portal."""
    token = credential.oauth2.access_token
    auth = {"Authorization": "Bearer " + token}
    r = httpx.get(f"{portal.URL}/api/purchase-orders",
                  headers=auth)
    if r.status_code != 200:
        return {"error": f"portal said {r.status_code}"}
    return r.json()


def tool():
    return AuthenticatedFunctionTool(
        func=supplier_orders,
        auth_config=AuthConfig(
            auth_scheme=scheme,
            raw_auth_credential=credential()),
        response_for_auth_required={
            "pending": "waiting for the user's consent"})
