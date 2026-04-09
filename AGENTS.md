# Biolastic Hermes Runtime

Single Hermes runtime for Biolastic on Ubuntu Desktop.

## Runtime
- Name: biolastic
- User: biolastic
- Root: /home/biolastic/hermes

## Agents
- main
- strategist
- ads
- health
- procurement
- community

## Core rules
- One runtime only
- Agents only use their own assigned skills
- Main routes and approves; Main does not own all specialist skills
- All task state and outputs must be file-backed
- All project files live under /home/biolastic/*
- Root actions only via root-bridge wrappers
- Telegram is the primary command surface
- Browser is visible and persistent
- Use Camoufox/stealth for 403-sensitive research
- Budget changes require explicit human approval
- Never claim a check was done if it was not done

## Main paths
- skills/: agent skill folders
- ops/tasks/: task state
- ops/reports/: reports
- ops/briefs/: short outputs
- ops/logs/: runtime logs
- memory/: implemented, planned, work-done, decisions, blockers

## Operating pattern
specialist group -> specialist skill -> artifact write -> main summary -> approval/action
