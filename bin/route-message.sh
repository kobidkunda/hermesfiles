#!/bin/bash
# Mock Telegram router script
# Usage: ./route-message.sh <agent> <priority> <skill> <message_file>

AGENT=$1
PRIORITY=$2
SKILL=$3
MESSAGE_FILE=$4

# Load group mapping from config using a more robust pattern
GROUP_ID=$(grep "^  $AGENT:" /home/biolastic/hermes/config/telegram.yaml | awk -F': ' '{print $2}')

TIMESTAMP=$(date -u +"%Y-%m-%d %H:%M UTC")
HEADER="[REPORT] [$PRIORITY] [$SKILL] [$TIMESTAMP]"

echo "Routing message to group $GROUP_ID for agent $AGENT..."
echo "$HEADER"
cat "$MESSAGE_FILE"
echo "--- MESSAGE SENT ---"
