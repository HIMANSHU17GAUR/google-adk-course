EXPLAIN QUERY PLAN SELECT * FROM bookings WHERE arrive = '2027-01-08';
CREATE INDEX by_arrival ON bookings (arrive);
EXPLAIN QUERY PLAN SELECT * FROM bookings WHERE arrive = '2027-01-08';
EXPLAIN QUERY PLAN SELECT * FROM guests WHERE email = 'asha@example.com';
