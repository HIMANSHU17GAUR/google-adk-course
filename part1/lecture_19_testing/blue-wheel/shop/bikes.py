"""The little database of Blue Wheel. Everything here is invented."""

TODAY = "2027-06-14"  # a Monday

PRICES = {"city bike": 18, "mountain bike": 28, "kids bike": 10, "e-bike": 39}

BOOKINGS = {
    "B-201": {"name": "Nina Falk", "bike": "city bike", "day": "2027-06-18", "paid": 36},
    "B-202": {"name": "Omar Reyes", "bike": "e-bike", "day": "2027-06-15", "paid": 39},
    "B-203": {"name": "Lea Brandt", "bike": "kids bike", "day": "2027-06-26", "paid": 20},
}

FULL = {("e-bike", "2027-06-19"), ("mountain bike", "2027-06-19")}
