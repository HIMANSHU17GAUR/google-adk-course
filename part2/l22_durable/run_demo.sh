#!/bin/bash
# Crash a job halfway, then resume it from the saved events.
rm -f jobs.db steps.log
echo "--- run 1: the power fails during build_report"
CRASH=1 python crash_resume.py start
echo "exit code: $?"; cat steps.log
echo "--- run 2: a new process resumes the same invocation"
python crash_resume.py resume
echo "--- every step that ran, in order:"; cat steps.log
