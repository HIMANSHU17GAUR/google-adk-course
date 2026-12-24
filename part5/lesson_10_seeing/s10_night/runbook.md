# Guests cannot book

Alarm: booking fails 5 times in 10 minutes, in one hotel
Last tried on: __________   by: __________

1. Which hotel, since when, and which error?
   python ask.py LOG tool=booking severity=ERROR by=hotel,error
   Not "lock timeout"? Go to step 6.
2. Tell the front desk: take bookings by phone for now.
3. Who blocks? Run the query below.
   Write down the program, its pid, and the time.
4. A job that can run again later?
   Yes: SELECT pg_terminate_backend(pid);
   No, or you are not sure: go to step 6.
5. Repeat step 1. No new errors? Tell the front desk.
6. Call the owner of the database: __________

The query for step 3:

SELECT job.pid, job.application_name, job.state,
       now() - job.xact_start AS since
  FROM pg_stat_activity AS guest
  JOIN pg_stat_activity AS job
    ON job.pid = ANY (pg_blocking_pids(guest.pid));
