# Runbook: what to do when StayDesk is ill

First: tell the front desk by phone. They answer the guests.

## The model gives no answer
You see: many log lines `model: ServerError` or `TimeoutError`.
1. Do nothing for 5 minutes. Guests get plan B already.
2. Look at the status page of Google Cloud.
3. Longer than 30 minutes: put a note on the hotel's page.

## StayDesk says wrong things
1. Switch it off: `curl -u me -X POST .../switch/off`
2. Go back to the last good version.
3. Write the bad chat into `checks.py`, then repair.
4. Run the gate. Then `.../switch/on`.

## The database is gone
You see: `NO TICKET` in the log. The switch does not work now!
1. Did somebody change a password or a setting today?
2. Wait 2 minutes: a second zone takes over alone.
3. Still gone: restore. See BACKUP.md.

## After it
Write the postmortem in the first three days.
