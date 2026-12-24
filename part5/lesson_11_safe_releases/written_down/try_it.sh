#!/bin/bash
# Real Terraform, but the cloud is a stand-in on the laptop.
#   bash try_it.sh          you need terraform and curl
# `terraform init` loads the Google provider from the internet.
set -e
cd "$(dirname "$0")"
if [ ! -f small_cloud.tf ]; then
  echo "small_cloud.tf is not here. Without it, Terraform"
  echo "talks to the real Google Cloud. So we stop."
  exit 1
fi
rm -rf work && mkdir work && cp ./*.tf work && cd work
export CHECKPOINT_DISABLE=1 TF_IN_AUTOMATION=1
export TF_VAR_box=shelf/app:v1
terraform init -no-color > init.log
export HTTPS_PROXY=http://127.0.0.1:9 NO_PROXY=127.0.0.1  # a wall
python ../small_cloud.py & trap "kill $!" EXIT
sleep 1

plan() {  # the news of the plan, and its exit code
  set +e
  terraform plan -no-color -detailed-exitcode > plan.log
  code=$?
  set -e
  grep -E "$1|^Plan|^No changes" plan.log | sed -E 's/^ +//'
  echo "exit code $code"
}
change() {  # somebody changes the real thing, not the page
  at=127.0.0.1:8140/v2/projects/my-project/locations/us-central1
  curl -s "$at/services/staydesk" | sed "s#$1#$2#" \
    | curl -s -X PATCH -d @- "$at/services/staydesk" > /dev/null
}

echo "== the first time"; plan "will be created"
terraform apply -no-color -auto-approve > apply.log
echo "== after apply"; plan none
echo "== somebody clicks 2Gi in the Console"
change 512Mi 2Gi; plan "memory.*->"
change 2Gi 512Mi
echo "== the pipeline brings version 2, no lifecycle rule"
change app:v1 app:v2
sed -i.bak '/lifecycle/,/^  }/d' main.tf; plan "image.*->"
mv main.tf.bak main.tf
echo "== the same, with the lifecycle rule"; plan "image.*->"
echo "== a new name in the file"
sed -i.bak 's/= "staydesk"/= "stay-desk"/' main.tf; plan "be replaced"
terraform apply -no-color -auto-approve 2>&1 \
  | grep Error: | cut -d' ' -f1-7  # the first words are enough
