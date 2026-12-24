#!/bin/bash
# 40 small commits, and one of them makes a room too dear.
# Git finds it alone.      bash find_it.sh
export GIT_CONFIG_GLOBAL=/dev/null   # no private names
export GIT_AUTHOR_NAME=StayDesk GIT_COMMITTER_NAME=StayDesk
export GIT_AUTHOR_EMAIL=staydesk@example.com
export GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL

rm -rf many && mkdir many && cd many || exit 1
git init -q -b main
printf '__pycache__/\n*.db*\nrun.txt\n' > .gitignore
cp -r ../staydesk ../documents ../check_price.py .
git add -A && git commit -q -m "StayDesk as it is" && git tag good

for n in $(seq 1 40); do
  echo "Note $n for the hotel." >> documents/garden.md
  what="Garden: note $n"
  if [ "$n" = 27 ]; then             # hidden behind a nice name
    sed -i.bak 's/s.night < ?/s.night <= ?/' staydesk/tools.py
    rm staydesk/tools.py.bak
    what="Tidy up"
  fi
  git add -A && git commit -q -m "$what"
done

echo "commits since the good version:  $(git rev-list --count good..)"
git bisect start HEAD good > /dev/null 2>&1
git bisect run python check_price.py > run.txt 2>&1
grep "two nights" run.txt | cat -n
echo "the first bad commit:  $(git log -1 --format=%s refs/bisect/bad)"
git show refs/bisect/bad --format= -U0 -- staydesk | grep "^[-+] "
