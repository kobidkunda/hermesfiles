#!/bin/bash
set -euo pipefail
LOG_FILE="/home/biolastic/hermes/ops/logs/root-actions.log"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
echo "[$TIMESTAMP] BROWSER REPAIR by user $(whoami)" >> "$LOG_FILE"
chown -R biolastic:biolastic /home/biolastic/hermes/browser
chmod -R u+rwX /home/biolastic/hermes/browser
