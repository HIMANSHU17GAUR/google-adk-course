"""Model Armor helpers for this course.

Template paths are built from the project at run time and
are never printed: the course shows template ids only.
"""
import os
import subprocess
import time

LOCATION = os.getenv("MODEL_ARMOR_LOCATION", "us")
PREFIX = "course-backoffice"


def project():
    p = os.getenv("GOOGLE_CLOUD_PROJECT", "").strip()
    if not p:
        p = subprocess.run(
            ["gcloud", "config", "get-value", "project"],
            capture_output=True, text=True).stdout.strip()
    return p


def tid(kind):
    """Template id, e.g. course-backoffice-prompt."""
    return f"{PREFIX}-{kind}"


def template(kind):
    """Full resource path of one of our templates."""
    return (f"projects/{project()}/locations/{LOCATION}/"
            f"templates/{tid(kind)}")


def endpoint():
    if LOCATION == "global":
        return "modelarmor.googleapis.com"
    return f"modelarmor.{LOCATION}.rep.googleapis.com"


_CLIENT = None


def client():
    """One REST client for the regional endpoint."""
    global _CLIENT
    if _CLIENT is None:
        from google.api_core import client_options
        from google.cloud import modelarmor_v1
        opts = client_options.ClientOptions(
            api_endpoint=endpoint(),
            quota_project_id=project())
        _CLIENT = modelarmor_v1.ModelArmorClient(
            transport="rest", client_options=opts)
    return _CLIENT


def sanitize(text="", kind="prompt", data=None,
             data_type=None):
    """Screen text or file bytes: (result, seconds)."""
    from google.cloud import modelarmor_v1 as ma
    if data is not None:
        item = ma.DataItem(byte_item=ma.ByteDataItem(
            byte_data_type=data_type, byte_data=data))
    else:
        item = ma.DataItem(text=text)
    t0 = time.perf_counter()
    if kind == "response":
        res = client().sanitize_model_response(
            request=ma.SanitizeModelResponseRequest(
                name=template(kind),
                model_response_data=item))
    else:
        res = client().sanitize_user_prompt(
            request=ma.SanitizeUserPromptRequest(
                name=template(kind), user_prompt_data=item))
    return res.sanitization_result, time.perf_counter() - t0


def blocked(result):
    """True when any filter matched."""
    return result.filter_match_state.name == "MATCH_FOUND"


def screen(text, kind="prompt"):
    """Names of the filters that matched ([] = clean)."""
    result, _ = sanitize(text, kind)
    return [r[0] for r in rows(result) if r[1] == "MATCH"]


def _d(msg):
    from google.cloud import modelarmor_v1 as ma
    return ma.SanitizationResult.to_dict(
        msg, use_integers_for_enums=False)


def rows(result):
    """(filter, MATCH / no match / skipped, detail)."""
    out = []
    for name, fr in _d(result)["filter_results"].items():
        inner = next(iter(fr.values()), {})
        if "inspect_result" in inner:          # sdp
            inner = {**inner["inspect_result"],
                     "deid": inner.get("deidentify_result")}
        state = inner.get("match_state", "")
        run = inner.get("execution_state", "")
        status = ("MATCH" if state == "MATCH_FOUND" else
                  "skipped" if run == "EXECUTION_SKIPPED"
                  else "no match")
        out.append((name, status, _detail(inner)))
    return sorted(out)


def _detail(inner):
    level = inner.get("confidence_level", "")
    if level and "UNSPECIFIED" not in level:
        return level
    if "rai_filter_type_results" in inner:
        types = inner["rai_filter_type_results"]
        hits = [f"{k} {v.get('confidence_level', '')}"
                for k, v in types.items()
                if v.get("match_state") == "MATCH_FOUND"]
        return ", ".join(hits)
    if inner.get("findings"):
        return ", ".join(sorted({f["info_type"]
                                 for f in inner["findings"]}))
    if inner.get("malicious_uri_matched_items"):
        return ", ".join(i["uri"] for i in
                         inner["malicious_uri_matched_items"])
    msgs = inner.get("message_items") or []
    return "; ".join(m.get("message", "") for m in msgs)[:60]
