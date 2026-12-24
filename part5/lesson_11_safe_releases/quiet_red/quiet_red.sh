#!/bin/bash
# The gate is red. Does the pipeline notice it?
#   bash quiet_red.sh
python red_gate.py
echo "alone: exit code $?"

try() {  # $1 = the name, then the shell that runs step.sh
  name=$1; shift
  "$@" step.sh > /dev/null 2>&1
  echo "$name: exit code $?"
}

printf 'python red_gate.py\necho "the gate is done"\n' > step.sh
try "plain sh, one more line   " sh
try "sh with -e                " sh -e

echo 'python red_gate.py | tee gate.log' > step.sh
try "bash -e, with | tee       " bash -e
try "bash -eo pipefail, | tee  " bash -eo pipefail
rm -f step.sh gate.log
