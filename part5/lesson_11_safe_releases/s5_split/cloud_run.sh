#!/bin/bash
# A canary on Cloud Run, by hand. Look at your numbers in between.
echo "Read this file, and copy one line at a time."; exit 1
S="gcloud run services update-traffic staydesk"

# 1. The new version has its own address, and no guests.
gcloud run deploy staydesk --image "$BOX" --no-traffic --tag next

# 2. Five of 100. The others stay with the old version.
$S --to-tags next=5
$S --to-tags next=50

# 3. All guests to the newest version.
$S --to-latest

# The way back: everybody to the old version.
$S --to-revisions staydesk-00041-kot=100
