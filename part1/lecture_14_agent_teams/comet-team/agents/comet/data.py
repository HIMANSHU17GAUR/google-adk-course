"""Comet, a small internet company. Everything is invented."""

CUSTOMERS = {
    "C-1001": {"name": "Lena", "city": "Vienna", "plan": "Home 500", "phone_ending": "17"},
    "C-1002": {"name": "Tomás", "city": "Porto", "plan": "Home 100", "phone_ending": "62"},
    "C-1003": {"name": "Aiko", "city": "Osaka", "plan": "Home 1000", "phone_ending": "08"},
}
INVOICES = {
    "C-1001": [{"number": "R-88", "month": "November", "euros": 39.90}, {"number": "R-93", "month": "December", "euros": 39.90},
               {"number": "R-94", "month": "December", "euros": 39.90}],
    "C-1002": [{"number": "R-90", "month": "December", "euros": 24.90}],
    "C-1003": [{"number": "R-95", "month": "December", "euros": 54.90}],
}
LINES = {
    "C-1001": {"line": "ok", "router": "online", "download_mbit": 487, "wifi": "17 devices on one old channel"},
    "C-1002": {"line": "cable broken in the street", "router": "offline", "download_mbit": 0, "wifi": "off"},
    "C-1003": {"line": "ok", "router": "online", "download_mbit": 91, "wifi": "ok"},
}
PLANS = {"Home 100": 24.90, "Home 500": 39.90, "Home 1000": 54.90}
