#!/bin/sh
# lock_as.sh <role> <final name>: lock a report and give it its final name in findings/ (run in the run folder)
python evidence/scripts/lock_report.py . "$1" && mv "findings/blind-$1.md" "findings/$2.md" && sed -i "s/^- blind-$1.md/- $2.md/" findings/LOCKED.md && grep "^- $2.md" findings/LOCKED.md
