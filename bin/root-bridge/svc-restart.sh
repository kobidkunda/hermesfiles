#!/bin/bash
# Root bridge wrapper for service restarts
# Usage: sudo /home/biolastic/hermes/bin/root-bridge/svc-restart <service_name>

SERVICE=$1
LOG_FILE="/home/biolastic/hermes/ops/logs/root-actions.log"

TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
echo "[$TIMESTAMP] RESTART SERVICE: $SERVICE by user $(whoami)" >> "$LOG_FILE"

# Mock command
echo "Restarting $SERVICE..."
systemctl restart "$SERVICE" 2>> "$LOG_FILE"
