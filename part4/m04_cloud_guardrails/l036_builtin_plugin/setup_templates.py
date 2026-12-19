"""Create this course's Model Armor templates (only the
missing ones), then show what each one checks.

    python setup_templates.py
    python setup_templates.py --try relaxed   # floor demo

Template ids only: the project never appears on screen.
"""
import argparse
import json
from pathlib import Path

from google.api_core import exceptions
from google.cloud import modelarmor_v1 as ma

from backoffice import armor

HERE = Path(__file__).parent
KINDS = ["prompt", "prompt-low", "tool", "response", "image"]


def create(kind):
    parent = (f"projects/{armor.project()}"
              f"/locations/{armor.LOCATION}")
    body = (HERE / "templates" / f"{kind}.json").read_text()
    try:
        armor.client().create_template(
            parent=parent, template_id=armor.tid(kind),
            template=ma.Template.from_json(body))
        print(f"created   {armor.tid(kind)}")
    except exceptions.Conflict:
        print(f"exists    {armor.tid(kind)}")
    except exceptions.GoogleAPICallError as e:
        print(f"REJECTED  {armor.tid(kind)}: {e.reason}")
        floor_violations(e)


def floor_violations(error):
    """What the floor demands (no resource names)."""
    for d in error.details:
        meta = d.get("metadata", {}) if isinstance(d, dict) \
            else getattr(d, "metadata", {})
        if "violations" not in meta:
            continue
        print(f"  {'setting':<20}{'floor':<17}template")
        for name, v in json.loads(meta["violations"]).items():
            for f in v.get("raiFilters", [v]):
                lv = f.get("confidenceLevel", f)
                what = f.get("filterType", name[:18])
                print(f"  {what:<20}{lv['floorSettings']:<17}"
                      f"{lv['templateSettings'][:22]}")


def short(level):
    return level.name.replace("_AND_ABOVE", "+") \
        .replace("CONFIDENCE_LEVEL_UNSPECIFIED", "-")


def summary():
    print(f"\n{'template':<29}{'injection':<11}"
          f"{'RAI':<9}{'URLs':<6}{'SDP':<7}")
    for kind in KINDS:
        name = armor.template(kind)
        t = armor.client().get_template(name=name)
        f = t.filter_config
        pi = f.pi_and_jailbreak_filter_settings
        on = pi.filter_enforcement.name == "ENABLED"
        pi = short(pi.confidence_level) if on else "off"
        rai = {short(r.confidence_level)
               for r in f.rai_settings.rai_filters} or {"off"}
        uri = f.malicious_uri_filter_settings \
            .filter_enforcement
        sdp = "basic" if f.sdp_settings.basic_config \
            .filter_enforcement.name == "ENABLED" else "-"
        print(f"{armor.tid(kind):<29}{pi:<11}"
              f"{'/'.join(sorted(rai)):<9}"
              f"{'on' if uri.name == 'ENABLED' else 'off':<6}"
              f"{sdp:<7}")
    print(f"\nlocation: {armor.LOCATION}   endpoint: "
          f"{armor.endpoint()}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--try", dest="kind")
    a = p.parse_args()
    if a.kind:
        create(a.kind)
    else:
        for kind in KINDS:
            create(kind)
        summary()
