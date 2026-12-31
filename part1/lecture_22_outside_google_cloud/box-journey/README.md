# box-journey: the same agent, outside of Google Cloud

The project of Lecture 22 (Google ADK course, Part 1). The company desk from Lecture 21 goes on a
journey: a warehouse, the basement of a bank, another cloud, and an island with a bad line.
**The agent never changes. Only the settings around it change.** All people and companies are
invented. Nothing here creates anything in a cloud.

## Start on your laptop

    cp .env.example .env          # put in your project, or a key from AI Studio
    uv sync
    uv run --env-file .env uvicorn server.app:app --port 8080
    uv run python -m scripts.ask http://localhost:8080 chat-1 "Where is order A-1001?"   # in a second window

## The suitcase (you need Docker)

    docker build -t company-desk:1 .
    docker save company-desk:1 | gzip > desk-1.tar.gz
    shasum -a 256 desk-1.tar.gz | tee desk-1.sum
    shasum -c desk-1.sum && docker load < desk-1.tar.gz

`box.env` uses a practice model. It needs no login, and it costs nothing.

## Stop 1: one machine

    sh places/machine.sh start 1              # the box and its database, with a restart rule
    docker exec desk sh -c 'kill 1'           # a crash. It comes back
    docker tag company-desk:1 company-desk:2
    sh places/update.sh 2                     # if it is not healthy, the old one comes back
    sh places/backup.sh count
    sh places/backup.sh save
    sh places/backup.sh restore chats-....dump
    sh places/safe.sh                         # a new password, and it lies in a safe
    uv run python -m scripts.morning          # a walk around the machine (needs a backup, and company-ca.pem from scripts.envelope)
    sh places/machine.sh stop                 # clean up. The volume "chats" stays
    docker volume rm chats safe

## Stop 2: the basement of a bank

A room without a way out, one gate with a list (`places/list.txt`), and one front door:

    sh places/basement.sh start
    docker exec desk python -m scripts.roads
    curl -k https://desk.localhost:8443/health
    sh places/basement.sh stop

Which addresses does your agent need? Listen to it:

    uv run python -m scripts.gate &
    HTTPS_PROXY=http://localhost:3128 uv run --env-file .env python -m scripts.desk "How is the payments service?"

A gate that opens the envelope, and the list of certificates:

    uv run python -m scripts.envelope &
    uv run python -m scripts.trust
    cat $(uv run python -m certifi) company-ca.pem > both.pem
    SSL_CERT_FILE=both.pem uv run python -m scripts.trust

Six letters at the door:

    uv run python -m scripts.company_login &
    uv run --env-file places/bank.env uvicorn server.app:app --port 8080 > server.log 2>&1 &
    uv run python -m scripts.try_letters

A real letter, and a clock that is wrong:

    uv run python -m scripts.clock

A badge from Google without a key file. `scripts/exchange.py` is an imitation, and its badge opens nothing:

    uv run python -m scripts.exchange &
    uv run python -m scripts.badge desk-basement
    uv run python -m scripts.badge coffee-robot

A letterbox for a building with no open door:

    sh places/letterbox.sh start
    uv run --env-file .env python -m scripts.one "How many coffee grinders do we have?"
    sh places/letterbox.sh stop

## Stop 4: the island

You need [Ollama](https://ollama.com) and `ollama pull gemma4:e2b` (4.6 GB).

    MODEL=house AT_ONCE=1 uv run --env-file .env python -m scripts.fifty   # about ten minutes
    uv run --env-file .env python -m scripts.repair                        # three mistakes, before and after
    uv run --env-file .env python -m scripts.line                          # the line breaks, and it comes back
    uv run --env-file .env python -m scripts.who_hears one                 # which words leave the building?
    uv run --env-file .env python -m scripts.who_hears two

The list for later, for everything that needs the mainland:

    uv run python -m scripts.later ask "I want my money back for order A-1001, it is broken."
    CRASH=1 uv run python -m scripts.later send    # the cable breaks again, in the middle
    uv run python -m scripts.later send            # nothing happens twice

## The settings

| Setting | Values |
|---|---|
| `MODEL` | a Gemini model, or `house` for the small model with Ollama, or `practice` for tests |
| `LOGIN` | `test` only on a laptop, or `company` for signed letters from your own login |
| `LOGIN_KEYS`, `LOGIN_ISSUER`, `LOGIN_AUDIENCE` | for `company`: where the public keys are, who writes the letters, and for whom |
| `DATABASE` | where the chats are |
| `PLACE` | the name of the place. With `LOGIN=test`, only `laptop` is allowed |

## Tests

    uv run pytest

Stop the programs in the background with `kill %1`, and `ollama rm gemma4:e2b` gives you 4.6 GB back.
