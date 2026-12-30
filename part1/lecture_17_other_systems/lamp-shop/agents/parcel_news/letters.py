"""The letters of the lamp shop. In this lesson, a letter is only a line in a file."""

from pathlib import Path

LETTERS, CLOSED = Path("letters.txt"), Path("post_office_closed")
CUSTOMERS = {"RF-4471": {"customer": "Ida Berg", "what": "a green desk lamp"}, "RF-4472": {"customer": "Tom Weber", "what": "a small lighthouse lamp"}}


def find_customer(parcel: str) -> dict:
    """Finds the customer of a parcel."""
    return CUSTOMERS.get(parcel, {"error": f"We don't know the parcel {parcel}."})


def write_to_customer(customer: str, text: str) -> str:
    """Writes one letter to a customer."""
    if CLOSED.exists():
        raise ConnectionError("The post office is closed.")
    with LETTERS.open("a") as file:
        file.write(f"To {customer}: {' '.join(text.split())}\n")
    return "The letter is on its way."
