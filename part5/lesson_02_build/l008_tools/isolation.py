"""Two connections, one room. Who sees the change, and when?"""
from hotel_db import connect, create

ROOM = " WHERE room_type = 'seaview-family' AND night = '2027-01-08'"


def free(db):
    return db.execute("SELECT free FROM stock" + ROOM).fetchone()[0]


if __name__ == "__main__":
    create("isolation.db").close()
    arjun, ravi = connect("isolation.db"), connect("isolation.db")

    arjun.execute("BEGIN IMMEDIATE")
    arjun.execute("UPDATE stock SET free = free - 1" + ROOM
                  + " AND free > 0")
    print("Arjun has taken the room, but not committed")
    print("  Arjun sees", free(arjun), "free")
    print("  Ravi sees", free(ravi), "free")

    arjun.execute("COMMIT")
    print("Arjun commits")
    print("  Ravi sees", free(ravi), "free")
