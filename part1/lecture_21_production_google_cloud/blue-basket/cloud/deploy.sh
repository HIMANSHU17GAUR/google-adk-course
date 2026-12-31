#!/bin/sh
# A new release for Cloud Run: sh cloud/deploy.sh 1.0.0
# The administrator has created the accounts, the shelf, the secret and the database before.
set -e
PROJECT=my-adk-project
NUMBER=123456789012
REGION=europe-west1
IMAGE=$REGION-docker.pkg.dev/$PROJECT/agents/company-desk:$1

gcloud builds submit . --project=$PROJECT --region=$REGION \
  --config=cloud/build.yaml --substitutions=_IMAGE=$IMAGE

# --no-traffic: the new release waits, no guest sees it. Leave it out for the very first release.
gcloud run deploy company-desk --project=$PROJECT --region=$REGION --image=$IMAGE \
  --service-account=desk-run@$PROJECT.iam.gserviceaccount.com \
  --no-allow-unauthenticated --iap \
  --min-instances=1 --max-instances=5 --concurrency=20 \
  --memory=1Gi --cpu=1 --timeout=120 \
  --add-cloudsql-instances=$PROJECT:$REGION:desk \
  --set-secrets=DATABASE=desk-database:3 \
  --set-env-vars=LOGIN=iap,IAP_AUDIENCE=/projects/$NUMBER/locations/$REGION/services/company-desk,GOOGLE_CLOUD_PROJECT=$PROJECT,GOOGLE_CLOUD_LOCATION=eu,GOOGLE_GENAI_USE_ENTERPRISE=TRUE \
  --no-traffic --tag=new
