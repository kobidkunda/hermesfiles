#!/bin/bash
# Root bridge wrapper for permission fixes
# Usage: sudo /home/biolastic/hermes/bin/root-bridge/fix-perms

LOG_FILE="/home/biolastic/hermes/ops/logs/root-actions.log"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")

echo "[$TIMESTAMP] FIX PERMS by user $(whoami)" >> "$LOG_FILE"

# Ensure all files are owned by biolastic and readable
chown -R biolastic:biolastic /home/biolastic/hermes/
chmod -R u+rw /home/biolastic/hermes/
