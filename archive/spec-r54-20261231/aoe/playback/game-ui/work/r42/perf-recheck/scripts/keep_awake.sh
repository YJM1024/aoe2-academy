#!/bin/bash
# Holds UserIsActive=1 (+ display/system awake) by cycling short caffeinate -u assertions every ~6 s.
# Without it this Mac enters Deep Idle / Maintenance Sleep every ~20 s and page performance.now() freezes.
while true; do caffeinate -u -d -i -t 6; sleep 0.2; done
