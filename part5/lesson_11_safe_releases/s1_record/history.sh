#!/bin/bash
# Makes a small project with two versions, in the folder project/
#   bash history.sh
set -e
export GIT_CONFIG_GLOBAL=/dev/null   # no private names
export GIT_AUTHOR_NAME=StayDesk GIT_COMMITTER_NAME=StayDesk
export GIT_AUTHOR_EMAIL=staydesk@example.com
export GIT_COMMITTER_EMAIL=staydesk@example.com
export GIT_AUTHOR_DATE="2027-01-05T10:00:00+05:30"
export GIT_COMMITTER_DATE=$GIT_AUTHOR_DATE

save() { # save "what changed" v1
  git add -A
  git commit -q -m "$1"
  git tag "$2"
  python record.py "$2" > /dev/null
}

rm -rf project && mkdir project && cd project
git init -q -b main
printf 'records/\n__pycache__/\n*.db*\n' > .gitignore
cp -r ../staydesk ../documents ../requirements.lock .
cp ../record.py ../listener.py ../compare.py .
save "StayDesk as it is" v1

# Marketing wants one new sentence. Two more things slip in.
git apply ../changes/today.patch
save "Friendlier: one nice detail" v2

git log --format="%h  %D  %s" --reverse
git diff --stat v1 v2
