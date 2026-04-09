# community-inbox-monitor

## Description
Monitors Facebook/Instagram inboxes for new enquiries.

## Configuration
allowed_agents:
  - community

## Execution
1. Fetch latest messages from social inboxes.
2. Triage sentiment and intent.
3. Write draft replies to ops/briefs/community-replies.md.
4. Notify Community Telegram group.
