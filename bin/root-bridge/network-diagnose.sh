#!/bin/bash
set -euo pipefail
LOG_FILE="/home/biolastic/hermes/ops/logs/root-actions.log"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
echo "[$TIMESTAMP] NETWORK DIAGNOSE by user $(whoami)" >> "$LOG_FILE"
ip addr && ip route
