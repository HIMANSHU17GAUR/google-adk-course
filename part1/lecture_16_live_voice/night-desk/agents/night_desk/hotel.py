"""What the night desk knows about the Hotel Seagull, and what it can do."""

GUESTS = {7: "Brown", 9: "Rossi", 12: "Miller"}
wake_ups: dict[int, str] = {}
notes: list[str] = []


def hotel_facts(topic: str) -> str:
    """Facts about the hotel. topic: breakfast, wifi, checkout, parking, pool, coffee or town."""
    facts = {
        "breakfast": "Breakfast is from 7 to 10. On Sunday, it is until 11.",
        "wifi": "The network is called Seagull. The password is on the key card.",
        "checkout": "Please leave the room before 11.",
        "parking": "Parking is behind the house. It is free for guests.",
        "pool": "The pool opens at 8. At night, it is closed.",
        "coffee": "There is a coffee machine on the first floor, next to the stairs. It works all night, and it is free.",
        "town": "The beach is five minutes away. You can climb the old lighthouse, it opens at 10. Boats to the seals leave at 11 and at 3. "
                "The aquarium is good when it rains. On Saturday, there is a market. The best ice cream is at Luigi's, at the harbour.",
    }
    return facts.get(topic.lower(), "I don't know that. Please write a note for Nora.")


def heating_help(code: str) -> str:
    """What to do when the heating shows a code, for example E1."""
    codes = {"E1": "Close the window. The heating stops when the window is open.",
             "E4": "Press the red button for five seconds. After one minute, it is warm again."}
    return codes.get(code.upper(), "I don't know this code. Please write a note for Nora.")


def set_wake_up_call(room: int, time: str) -> str:
    """Wakes a guest up with a phone call. time is like 06:15."""
    wake_ups[room] = time
    return f"Room {room} gets a call at {time}."


def note_for_nora(room: int, text: str) -> str:
    """Nora is the owner. She reads the notes at six in the morning."""
    notes.append(f"Room {room}: {text}")
    return "Nora reads it at six."
