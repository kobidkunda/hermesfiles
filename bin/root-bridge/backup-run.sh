#!/bin/bash
set -euo pipefail
ROOT="/home/biolastic/hermes"
LOG_FILE="$ROOT/ops/logs/root-actions.log"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
DEST="$ROOT/backups/hermes-$(date -u +%Y%m%d%H%M%S).tar.gz"
echo "[$TIMESTAMP] BACKUP RUN by user $(whoami) -> $DEST" >> "$LOG_FILE"
tar -czf "$DEST" -C /home/biolastic hermes
