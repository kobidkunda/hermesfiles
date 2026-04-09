#!/bin/bash
set -euo pipefail
LOG_FILE="/home/biolastic/hermes/ops/logs/root-actions.log"
TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
echo "[$TIMESTAMP] PKG INSTALL: $* by user $(whoami)" >> "$LOG_FILE"
apt-get install -y "$@" 2>> "$LOG_FILE"
