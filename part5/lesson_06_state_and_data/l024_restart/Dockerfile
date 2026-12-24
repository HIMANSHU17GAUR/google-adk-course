# The recipe for the box of StayDesk
FROM python:3.13-slim

WORKDIR /app

# 1. The libraries: they change rarely
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Our code: it changes every day
COPY . .

# 3. A user without power
RUN useradd --create-home guide && mkdir /data && chown guide /data
USER guide

# 4. Settings, but never secrets
ENV STAYDESK_DB=/data/staydesk.db \
    LIBRARY_DB=/data/library.db \
    CHATS_DB=/data/chats.db \
    PORT=8080

# 5. What happens when the box starts
CMD exec uvicorn app:app --host 0.0.0.0 --port $PORT \
    --timeout-graceful-shutdown 8
