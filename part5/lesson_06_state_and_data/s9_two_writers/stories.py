"""Four stories with two connections, A and B, step by step.

Each one returns True when the bad thing has happened.
"""

TABLES = """
CREATE TABLE stock AS SELECT 5 AS free;
CREATE TABLE desk (name TEXT, on_duty BOOL);
INSERT INTO desk VALUES ('Meera', true), ('Arjun', true)"""
FREE = "SELECT free FROM stock"
ON_DUTY = "SELECT count(*) FROM desk WHERE on_duty"
GO_HOME = "UPDATE desk SET on_duty = false WHERE name = %s"


def number(db, ask):
    """The one number that this question returns."""
    return db.execute(ask).fetchone()[0]


def sees_open_work(a, b):
    """B has not committed. Does A see it?"""
    b.execute("UPDATE stock SET free = 0")
    return number(a, FREE) == 0


def sees_two_answers(a, b):
    """A reads twice. B commits between. Two answers?"""
    first = number(a, FREE)
    b.execute("UPDATE stock SET free = 0")
    b.commit()
    return number(a, FREE) != first


def loses_an_update(a, b):
    """Both read 5, and both write 4."""
    free_a, free_b = number(a, FREE), number(b, FREE)
    a.execute("UPDATE stock SET free = %s", [free_a - 1])
    a.commit()
    b.execute("UPDATE stock SET free = %s", [free_b - 1])
    b.commit()
    return True


def leaves_the_desk_empty(a, b):
    """You may go home if one person stays. Both look, both go."""
    for db, name in ((a, "Meera"), (b, "Arjun")):
        assert number(db, ON_DUTY) == 2
    a.execute(GO_HOME, ["Meera"])
    b.execute(GO_HOME, ["Arjun"])
    a.commit()
    b.commit()
    return True
