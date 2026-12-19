"""Model Armor with advanced Sensitive Data Protection:
our own inspect template (what to find) and de-identify
template (how to hide it), used by a Model Armor template.

    python setup_sdp.py
"""
import json
from pathlib import Path

from google.api_core import exceptions
from google.cloud import modelarmor_v1 as ma

from backoffice import armor, sdp

HERE = Path(__file__).parent
INSPECT = "course-backoffice-inspect"
DEID = "course-backoffice-deid"
# DLP reports "already in use" as a 400, not a 409
EXISTS = (exceptions.Conflict, exceptions.InvalidArgument)


def dlp_templates():
    c = sdp.client()
    try:
        c.create_inspect_template(request={
            "parent": sdp.parent(), "template_id": INSPECT,
            "inspect_template": {"inspect_config":
                                 sdp.inspect_config(
                                     False, rules=True)}})
        print(f"created   {INSPECT} (what to find)")
    except EXISTS:
        print(f"exists    {INSPECT} (what to find)")
    how = sdp.transformation("label")
    try:
        c.create_deidentify_template(request={
            "parent": sdp.parent(), "template_id": DEID,
            "deidentify_template": {
                "deidentify_config": how}})
        print(f"created   {DEID} (how to hide it)")
    except EXISTS:
        print(f"exists    {DEID} (how to hide it)")


def armor_template():
    body = json.loads((HERE / "templates/prompt.json")
                      .read_text())
    body["filterConfig"]["sdpSettings"] = {"advancedConfig": {
        "inspectTemplate": f"{sdp.parent()}"
                           f"/inspectTemplates/{INSPECT}",
        "deidentifyTemplate": f"{sdp.parent()}"
                              f"/deidentifyTemplates/{DEID}"}}
    try:
        armor.client().create_template(
            parent=f"projects/{armor.project()}/locations/"
                   f"{armor.LOCATION}",
            template_id=armor.tid("sdp"),
            template=ma.Template.from_json(json.dumps(body)))
        print(f"created   {armor.tid('sdp')} (Model Armor)")
    except EXISTS:
        print(f"exists    {armor.tid('sdp')} (Model Armor)")


if __name__ == "__main__":
    dlp_templates()
    armor_template()
