#!/bin/bash
# Examples from the documentation. Not run for this video.
gcloud pubsub topics create booking-confirmed dead-letters

gcloud tasks queues create letters \
    --location=us-central1 \
    --max-concurrent-dispatches=5 \
    --max-dispatches-per-second=5 \
    --max-attempts=5 --min-backoff=10s

gcloud pubsub subscriptions create letters \
    --topic=booking-confirmed \
    --ack-deadline=60 \
    --min-retry-delay=10s --max-retry-delay=600s \
    --dead-letter-topic=dead-letters \
    --max-delivery-attempts=5 \
    --expiration-period=never

# The dead letters need a reader. Without one, they are lost.
gcloud pubsub subscriptions create dead-letters \
    --topic=dead-letters --expiration-period=never

# Pub/Sub needs two rights, or no message goes to dead-letters.
# Find the number: gcloud projects describe my-project
NUMBER=123456789012
ROBOT="service-$NUMBER@gcp-sa-pubsub.iam.gserviceaccount.com"
gcloud pubsub topics add-iam-policy-binding dead-letters \
    --member="serviceAccount:$ROBOT" \
    --role=roles/pubsub.publisher
gcloud pubsub subscriptions add-iam-policy-binding letters \
    --member="serviceAccount:$ROBOT" \
    --role=roles/pubsub.subscriber
