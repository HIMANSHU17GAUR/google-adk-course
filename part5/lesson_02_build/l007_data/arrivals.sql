SELECT g.name, r.name AS room, h.city
FROM bookings b
JOIN guests g     ON g.id = b.guest
JOIN room_types r ON r.id = b.room_type
JOIN hotels h     ON h.id = r.hotel
WHERE b.arrive = ? AND b.status = 'booked'
