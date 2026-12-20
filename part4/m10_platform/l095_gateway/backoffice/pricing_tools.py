"""Two versions of one tool: the supplier's price for an item.
The leaky one makes three everyday mistakes; the tidy one
fixes them. Same API, same answers when nothing goes wrong."""
import logging
import os

import httpx

from .supplier_api import PRICES, URL

log = logging.getLogger("backoffice.pricing")


def supplier_price_leaky(item: str) -> dict:
    """Get KitchenPro's current price for an item."""
    key = os.environ["SUPPLIER_API_KEY"]
    url = f"{URL}/v1/prices/{item}?key={key}"   # key in URL
    log.info("calling supplier: %s", url)        # and in logs
    try:
        r = httpx.get(url)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError as e:
        return {"error": str(e)}      # the text holds the URL


def supplier_price(item: str) -> dict:
    """Get KitchenPro's current price for an item."""
    headers = {"X-Api-Key": os.environ["SUPPLIER_API_KEY"]}
    log.info("calling supplier for %r", item)
    r = httpx.get(f"{URL}/v1/prices/{item}", headers=headers)
    if r.status_code == 404:
        return {"error": f"KitchenPro does not sell {item!r}",
                "they_sell": sorted(PRICES)}
    if r.status_code != 200:
        return {"error": f"supplier error {r.status_code}"}
    return r.json()
