# A first try. It works, but it is slow, big and unsafe.
FROM python:3.12
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
ENV GOOGLE_API_KEY=this-is-a-made-up-key
CMD uvicorn app:app --port 8080
