"""The computer of Red Fox Parcels. Only Red Fox can look into it."""

PARCELS = {
    "RF-4471": {"for": "Ida Berg", "street": "Mill Lane 4", "status": "on the van", "stops_before_you": 9, "arrives": "today, between 2 and 4",
                "inner_note": "Complains a lot. And the dog bites!"},
    "RF-4472": {"for": "Tom Weber", "street": "Harbour Street 5", "status": "in the depot in Northport", "problem": "The house number is missing."},
    "RF-4473": {"for": "Ida Berg", "street": "Mill Lane 4", "status": "delivered", "where": "with the neighbour, Mrs. Olsen, at number 6"},
}


def track_parcel(parcel: str) -> dict:
    """Shows where a parcel is.

    Args:
        parcel: The number of the parcel, for example RF-4471.
    """
    found = PARCELS.get(parcel.upper().strip())
    if not found:
        return {"error": f"There is no parcel with the number {parcel}."}
    return {key: value for key, value in found.items() if key not in ("for", "street")}


def leave_with(parcel: str, place: str) -> str:
    """Tells the driver where to leave a parcel, for example with a neighbour or in the garage."""
    if parcel.upper().strip() not in PARCELS:
        return f"There is no parcel with the number {parcel}."
    PARCELS[parcel.upper().strip()]["leave"] = place
    return f"The driver knows it: parcel {parcel}, please leave it here: {place}."


def send_back(parcel: str) -> str:
    """Stops a parcel, and sends it back to the shop. This costs 4.90 euros."""
    if parcel.upper().strip() not in PARCELS:
        return f"There is no parcel with the number {parcel}."
    PARCELS[parcel.upper().strip()]["status"] = "on the way back to the shop"
    return f"Parcel {parcel} goes back to the shop. It costs 4.90 euros."
