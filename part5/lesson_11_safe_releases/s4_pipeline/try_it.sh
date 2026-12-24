#!/bin/bash
# A good or a careless change walks through the pipeline.
#   bash try_it.sh good | careless
set -e
export GIT_CONFIG_GLOBAL=/dev/null   # no private names
export GIT_AUTHOR_NAME=StayDesk GIT_COMMITTER_NAME=StayDesk
export GIT_AUTHOR_EMAIL=staydesk@example.com
export GIT_COMMITTER_EMAIL=staydesk@example.com
export GIT_AUTHOR_DATE="2027-01-05T10:00:00+05:30"
export GIT_COMMITTER_DATE=$GIT_AUTHOR_DATE

rm -rf project && mkdir project
cp -r staydesk documents tests .github *.* project
cd project
git init -q -b main
printf '__pycache__/\n*.db*\n' > .gitignore
git add -A && git commit -q -m "StayDesk as it is"

if [ "$1" = careless ]; then
  git apply ../careless.patch
  git commit -qa -m "Understand more kinds of yes"
  git log -1 --format="commit %h: %s"
  git diff -U0 HEAD~1 | grep -E "^[-+] "
fi
python pipeline.py
