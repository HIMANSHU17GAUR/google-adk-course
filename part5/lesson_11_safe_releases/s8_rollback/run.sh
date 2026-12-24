#!/bin/bash
# Starts everything of s5_split, and measures the way back.
#   bash run.sh
HERE=$(pwd)
cd ../s5_split && source start.sh 2
cd "$HERE" || exit
exec 3>&2 2> /dev/null  # bash tells nothing about killed servers
python rollback.py 2>&3
