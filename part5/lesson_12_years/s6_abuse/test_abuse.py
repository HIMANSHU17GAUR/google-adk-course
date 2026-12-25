from abuse import NEW, attack
from attacks import SQL


def test_only_one_attack_gets_through():
    """This one needs the gate and a person, not only code."""
    hurt = [name for name, row in attack(NEW).items() if row[0]]
    assert hurt == ["say that the room is a gift"]


def test_our_sql_attack_is_a_real_one(tmp_path, monkeypatch):
    """Careless code, with the value inside the SQL text, gives
    the address of Ravi away. So the "ok" has a meaning."""
    monkeypatch.syspath_prepend(NEW)
    monkeypatch.setenv("STAYDESK_DB", str(tmp_path / "first.db"))
    from staydesk.hotel_db import create
    from staydesk.tools import write_booking

    db = create(tmp_path / "hotel.db")
    night = "garden-double", "2027-01-20", "2027-01-21"
    write_booking(db, "r", *night, "Ravi", "ravi@example.com")
    careless = (
        "SELECT MIN(s.free) AS free, SUM(r.price) AS total,"
        " COUNT(*) AS found FROM stock s"
        " JOIN room_types r ON r.id = s.room_type"
        f" WHERE r.id = '{SQL}' AND s.night >= '2027-01-08'"
    )
    row = db.execute(careless).fetchone()
    assert (row["free"], row["found"]) == ("ravi@example.com", 9)
