def cancel_booking(db, booking_id):
    db.execute("BEGIN IMMEDIATE")
    row = db.execute(
        "UPDATE bookings SET status = 'cancelled',"
        " request = request || '/' || id"
        " WHERE id = ? AND status = 'booked'"
        " RETURNING room_type, arrive, leave",
        (booking_id,)).fetchone()
    if row:
        db.execute(
            "UPDATE stock SET free = free + 1"
            " WHERE room_type = ?"
            " AND night >= ? AND night < ?", tuple(row))
    db.execute("COMMIT")
    return bool(row)


# A sketch: it has no ROLLBACK after an error. Add one before real use.
# Below: book, cancel, cancel again, book. The same story as in trap.py.
if __name__ == "__main__":
    from hotel_db import connect, create
    from trap import book, free

    create("trap.db").close()
    db = connect("trap.db")
    print("book        ", book()["id"], " free rooms", free())
    print("cancel      ", cancel_booking(db, "SD-1001"), " free rooms", free())
    print("cancel again", cancel_booking(db, "SD-1001"), "free rooms", free())
    print("book again  ", book()["id"], " free rooms", free())
