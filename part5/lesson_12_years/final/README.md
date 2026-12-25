# StayDesk

The front desk assistant of two small hotels: Seaview in Goa and
Garden in Jaipur. It shows free rooms, books after a clear yes,
answers from the hotel documents, and calls a person.

## Start it on your laptop
```
pip install -r requirements.lock
cp .env.example .env        # write your own password into it
export GOOGLE_API_KEY=...   # your own key
uvicorn app:app --port 8080
```
Guests: http://127.0.0.1:8080. Our people: /desk, with password.

## Before every change
```
pip install pytest          # once
python -m pytest tests      # seconds, no model
python gate.py              # minutes, with the real model
```

## Where is what?
| file | what it does |
|---|---|
| `staydesk/` | the agent, its tools, the booking workflow |
| `staydesk/care.py` | plan B, when a part of StayDesk is ill |
| `staydesk/guards.py` | rules that hold in every case |
| `app.py`, `people.py` | the pages for guests and our people |
| `RUNBOOK.md`, `BACKUP.md` | for a bad night |
