PRAGMA foreign_keys;
INSERT INTO bookings VALUES ('SD-3', 'r3', 99, 'seaview-double', '2027-01-08', '2027-01-10', 1300000, 'booked');
SELECT id, guest FROM bookings;
DELETE FROM bookings WHERE id = 'SD-3';
PRAGMA foreign_keys = ON;
INSERT INTO bookings VALUES ('SD-3', 'r3', 99, 'seaview-double', '2027-01-08', '2027-01-10', 1300000, 'booked');
