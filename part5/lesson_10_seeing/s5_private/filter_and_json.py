"""The filter and the JSON line: clean before, or clean after?

After json.dumps, one special text can break the line. So we
clean each value first, and make the JSON at the end.
"""

import json

from hide import hide

LINE = {
    "severity": "INFO",
    "message": "GET /find?name=%22Asha%22&mail=asha%40example.com",
    "ms": 21,
}


def clean_after(line):
    return hide(json.dumps(line))


def clean_before(line):
    return json.dumps(
        {
            key: hide(value) if isinstance(value, str) else value
            for key, value in line.items()
        }
    )


def is_json(text):
    try:
        json.loads(text)
        return "yes"
    except ValueError:
        return "NO"


if __name__ == "__main__":
    print(f"{'the filter runs':<26}{'still JSON?':<14}address there?")
    for name, way in (
        ("after json.dumps", clean_after),
        ("before, on each value", clean_before),
    ):
        text = way(LINE)
        found = "YES" if "example.com" in text else "no"
        print(f"{name:<26}{is_json(text):<14}{found}")
