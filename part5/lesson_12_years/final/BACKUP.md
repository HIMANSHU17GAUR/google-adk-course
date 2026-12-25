# Backup and restore

| question | answer |
|---|---|
| How much may we lose? (RPO) | 5 minutes of bookings |
| How long may it take? (RTO) | 1 hour |
| Where is the copy? | in another region |
| Who may delete it? | nobody of the team alone |

## The way back
1. Make a NEW database from the backup. Never over the old one.
2. Count: bookings, guests, tickets. Look at the last booking.
3. Change the address in the settings. Start a new version.
4. Call the guests of the minutes that we lost.

## Last restore test
2026-12-24, on a laptop, with the small PostgreSQL of s4_crash.
Next test: 2027-02
