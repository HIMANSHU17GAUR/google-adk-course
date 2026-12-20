"""Ask the Cedar policy engine: may this user do this action
on this resource, in this context? The decision comes with
the ids of the policies that decided it."""
import re

import cedarpy

from . import access, store

POLICIES = (access.HOME / "policy" / "backoffice.cedar") \
    .read_text()
IDS = re.findall(r'@id\("([^"]+)"\)', POLICIES)
ASSIGNED = {"C-01": ["meera"], "C-04": ["meera"]}


def ref(kind, key):
    return {"__entity": {"type": kind, "id": key}}


def entities():
    users = [{"uid": {"type": "User", "id": u},
              "attrs": {"role": p["role"],
                        "branch": p["branch"]},
              "parents": [{"type": "Role", "id": p["role"]}]}
             for u, p in access.DIRECTORY.items()]
    customers = [{"uid": {"type": "Customer", "id": c},
                  "attrs": {"branch": v["city"], "assigned": [
                      ref("User", u)
                      for u in ASSIGNED.get(c, [])]},
                  "parents": []}
                 for c, v in store.CUSTOMERS.items()]
    city = {c: v["city"] for c, v in store.CUSTOMERS.items()}
    orders = [{"uid": {"type": "Order", "id": o},
               "attrs": {"status": v["status"],
                         "branch": city[v["customer"]]},
               "parents": []}
              for o, v in store.ORDERS.items()]
    return users + customers + orders


def check(user, action, kind, key, **context):
    """(allowed, policy ids that decided it)."""
    request = {"principal": f'User::"{user}"',
               "action": f'Action::"{action}"',
               "resource": f'{kind}::"{key}"',
               "context": context}
    result = cedarpy.is_authorized(request, POLICIES,
                                   entities())
    why = [IDS[int(p.removeprefix("policy"))]
           if p.startswith("policy") else p
           for p in result.diagnostics.reasons]
    return result.allowed, why
