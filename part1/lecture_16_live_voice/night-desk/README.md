# Hotel Seagull: a voice agent for the night

The project of Lecture 16. The night desk answers the phone while everybody sleeps. The hotel, the guests and all numbers are invented. The voices of the guests are made by a computer, so you can try everything without a microphone.

## Start

```bash
uv sync
cp .env.example .env      # then write your project or your key into it
uv run python -m scripts.first_call
uv run adk web agents
```

Each program prints the call and saves it in the folder `calls`. The guest is in your left ear, the desk is in your right ear.

## Which file belongs to which topic?

| Topic | File |
|---|---|
| The agent and its tools | `agents/night_desk/agent.py`, `agents/night_desk/hotel.py` |
| A telephone without a microphone | `scripts/phone.py` |
| The voices of the guests | `scripts/make_guests.py`, `data/` |
| The first call | `scripts/first_call.py` |
| Sound is a row of numbers | `scripts/numbers.py` |
| What comes back during a call | `scripts/events.py` |
| The guest interrupts, with a good and a bad speaker | `scripts/interrupt.py` |
| How long does the desk wait? | `scripts/pause.py` |
| A television in the room, and push to talk | `scripts/television.py` |
| Other voices, and a guest who speaks Hindi | `scripts/voices.py` |
| Writing for the ear | `scripts/for_the_ear.py` |
| The desk promises a taxi, but it has no tool for it | `scripts/taxi.py` |
| A tool that needs nine seconds | `scripts/slow_tool.py` |
| A tool that reports again and again | `scripts/taxi_coming.py` |
| A photo during the call | `scripts/photo.py`, `data/heating.jpg` |
| An email address, first spoken, and then typed in the middle of the call | `scripts/typing_it.py` |
| A tool that watches the camera at the front door | `scripts/door.py` |
| The line is gone, and the guest calls again | `scripts/line_gone.py` |
| A call of eleven minutes | `scripts/long_call.py` |
| What does a call cost? | `scripts/bill.py`, `scripts/long_bill.py` |
| Save the call | `scripts/keep_sound.py` |
| Three models in a row | `scripts/cascade.py` |
| Somebody wants a room number | `scripts/trick.py` |
| Smoke in the corridor | `scripts/smoke.py` |
| Two desks, two voices, one call | `scripts/two_desks.py` |
| A check-in as a graph | `scripts/check_in.py` |
| A translator | `scripts/translate.py` |
| Three mistakes, and their messages | `scripts/wrong.py` |
| Our own web page with a call button | `web/server.py`, `web/phone.html` |
| Tests without a model | `tests/test_hotel.py` |
| Tests with a guest who really speaks | `tests/guests.evalset.json`, `tests/test_config.json` |

```bash
uv run pytest -q
uv run adk eval agents/night_desk tests/guests.evalset.json --config_file_path tests/test_config.json
uv run uvicorn web.server:app --port 8010
```

`scripts.translate` needs another location: `GOOGLE_CLOUD_LOCATION=global uv run python -m scripts.translate`

The fire alarm in `scripts/smoke.py` is only an example for a lesson. Real alarms need real alarm systems.
