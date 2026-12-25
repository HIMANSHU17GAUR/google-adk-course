# Postmortem: StayDesk gave no answers for 59 minutes

An invented example, for practice.
Date: 9 January 2027   Read together on: 12 January 2027

## What happened
We changed the password of the database at 21:40. The running
copy kept its open connections, so all looked well. At 23:05 a
new copy started with the old password, and could not work.

## Who was hurt
About 118 messages had no answer, for 59 minutes. Guests read
"Sorry, I cannot answer now". This is 59% of our error budget.

## Time line
21:40 change, 23:05 harm, 23:22 alert, 23:46 a person knows it,
23:52 cause found, 00:04 repaired, 00:20 nine guests informed.

## Why it could happen
1. Why no answers? The new copy had the wrong password.
2. Why? The change and the setting were two steps by hand.
3. Why did nobody see it at 21:40? Old connections still worked.
4. Why 41 minutes? The alert went to a mailbox, not to a phone.

## What went well
The porter knew whom to call. The log line named the cause.

## What we change
| what | who | until |
|---|---|---|
| Two valid passwords while we change | you | 2027-01-16 |
| Start a new copy after each change | you | 2027-01-13 |
| The alert rings a phone at night | you | 2027-01-13 |
| Practise this page with the porters | Meera | 2027-01-30 |

## How we know that it works
We change the password again on 20 January, at 11 in the morning.
The load test runs meanwhile. No message may fail.
