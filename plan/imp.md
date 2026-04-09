1. Locked decisions

This setup uses one Hermes runtime only under /home/biolastic/hermes. There is no prod/staging/admin split in the live deployment. The uploaded material originally used multiple profiles, but this rewrite intentionally collapses that into one simpler runtime because you asked for one clean setup only.

All project-owned files must live under /home/biolastic/*. That includes config, prompts, skills, memory, browser state, reports, logs, MCP configs, and automation outputs. Only unavoidable OS-level items such as systemd unit links, sudoers, package installs, and system binaries may live outside /home/biolastic, because Ubuntu itself requires that.

Most important change: agents do not get all skills. The uploaded blueprint gave Main Agent 100% permissions and all skills, but the task suite also clearly assigns specific tasks to specific agents. This rewrite uses the task-to-agent assignment as the source of truth, and each agent receives only the skills it actually needs. Main becomes orchestrator-only, not a giant catch-all worker.

The deployment keeps the same six logical agents and one Telegram bot with six group routes: Main, Strategist, Ads & Marketer, Health, Procurements, and Community. It also keeps the uploaded operating model where the bot routes by group, tasks write artifacts to files, outputs go to the correct Telegram group, and cross-agent coordination happens through Main rather than agents chatting directly to each other.

2. Final operating shape

There is one runtime:

runtime name: biolastic
runtime root: /home/biolastic/hermes
runtime user: biolastic

There are six logical agents inside that one runtime:

main
strategist
ads
health
procurement
community

Cross-agent flow is strict:

specialist agent runs its own skill
specialist posts full result to its own group
specialist posts short summary or approval need to Main
Main decides and triggers next step
next agent executes only if assigned

That preserves the audit trail and prevents circular agent behavior.

3. Directory structure under /home/biolastic

Use this structure:

/home/biolastic/
├── hermes/
│   ├── AGENTS.md
│   ├── SOUL.md
│   ├── RULES.md
│   ├── config/
│   │   ├── hermes.yaml
│   │   ├── models.yaml
│   │   ├── telegram.yaml
│   │   ├── routing.yaml
│   │   ├── permissions.yaml
│   │   ├── mcp-servers.yaml
│   │   └── secrets.env
│   ├── agents/
│   │   ├── main.md
│   │   ├── strategist.md
│   │   ├── ads.md
│   │   ├── health.md
│   │   ├── procurement.md
│   │   └── community.md
│   ├── skills/
│   │   ├── main/
│   │   ├── strategist/
│   │   ├── ads/
│   │   ├── health/
│   │   ├── procurement/
│   │   └── community/
│   ├── ops/
│   │   ├── tasks/
│   │   ├── briefs/
│   │   ├── reports/
│   │   ├── approvals/
│   │   ├── logs/
│   │   ├── audits/
│   │   ├── runbooks/
│   │   ├── metrics/
│   │   └── cron/
│   ├── memory/
│   │   ├── implemented.md
│   │   ├── planned.md
│   │   ├── work-done.md
│   │   ├── decisions.md
│   │   └── blockers.md
│   ├── browser/
│   │   ├── profile/
│   │   ├── downloads/
│   │   ├── screenshots/
│   │   └── sessions/
│   ├── mcp/
│   ├── runtime/
│   │   ├── run/
│   │   ├── tmp/
│   │   ├── pids/
│   │   └── locks/
│   ├── bin/
│   │   ├── start.sh
│   │   ├── stop.sh
│   │   ├── restart.sh
│   │   ├── health-check.sh
│   │   └── root-bridge/
│   ├── docs/
│   │   ├── setup/
│   │   ├── architecture/
│   │   ├── issues/
│   │   ├── changelog/
│   │   ├── handover/
│   │   └── implementation-logs/
│   └── backups/
└── Desktop/

This keeps the uploaded artifact-driven model intact, where every recurring task reads state from files, writes reports/briefs back to files, and then posts to Telegram.

4. Agent-specific skill ownership

This is the core rewrite.

Main Agent — orchestration only

Main should not hold every business skill. It should own only orchestration and executive-control skills:

lead-triage
daily-marketing-report
custom-print-brief
command-router
approval-manager
task-rerun
model-manager
report-publisher

Main does not own:

competitor crawling
landing-page auditing
ad sanity checks
abandoned-cart recovery
social comment handling

This matches the uploaded task suite better than the earlier “Main has everything” approach. Main remains command, approvals, conflict resolution, summaries, and escalation handling.

Strategist Agent — research and diagnostics

Strategist should own only research/analysis skills:

competitor-watch
ga4-anomaly-review
lagging-analysis
weekly-growth-review
search-console-opportunity-miner
landing-page-audit
biolastic-strategist-master
deerflow-research

Strategist does not own:

approvals
cart recovery
Gmail operational follow-ups
live publishing
root/infrastructure actions

This follows the uploaded strategist role: deep research, competitor tracking, growth analysis, Search Console mining, landing-page audits, and DeerFlow-backed synthesis.

Ads Agent — paid media and publishing

Ads should own only campaign and publishing skills:

roi-review
facebook-ads-sanity-check
campaign-diagnosis
creative-fatigue-check
audience-overlap-check
social-media-poster
utm-manager

Ads does not own:

competitor memory curation
procurement operations
lead qualification workflows
community reply routing
infrastructure monitoring

The uploaded roles make Ads the owner of Meta/Google monitoring, diagnosis, creative operations, and Postiz publishing. Although one file assigned social-media-poster to Community, the broader role definitions and task mapping fit better if publishing sits with Ads and Community handles engagement. This rewrite resolves that inconsistency explicitly.

Health Agent — infrastructure only

Health should own only monitoring and recovery skills:

health-monitor
mcp-health-check
service-health-check
browser-health-check
backup-verification
cron-verification
incident-retry
403-watchdog

Health does not own:

ads analysis
strategy generation
lead follow-ups
social replies
content publishing

This follows the uploaded health role exactly: monitor MCPs and services, notify Main, retry fixes up to 3 times, then escalate.

Procurement Agent — recovery and operational follow-up

Procurement should own:

abandoned-cart-recovery
sample-kit-followup
google-workspace-ops
vendor-research
quote-leakage-review
procurement-report

Procurement does not own:

paid media checks
strategy synthesis
infrastructure health
community engagement

The task-suite mapping assigns abandoned-cart recovery, sample follow-ups, and Google Workspace operations to Procurement, and the broader role describes vendor and tender workflows. This rewrite keeps those together.

Community Agent — engagement only

Community should own:

community-inbox-monitor
comment-monitor
dm-triage
reply-draft
sentiment-route
review-request

Community does not own:

post publishing
campaign diagnosis
competitor crawling
order recovery
infrastructure checks

This matches the uploaded community role: monitor Facebook/Instagram, detect enquiries, draft replies, route complaints and leads onward.

5. Skill folder layout

Do not use one shared skill pool for all agents. Use physical separation:

/home/biolastic/hermes/skills/
├── main/
│   ├── lead-triage/
│   ├── daily-marketing-report/
│   ├── custom-print-brief/
│   ├── command-router/
│   ├── approval-manager/
│   ├── task-rerun/
│   ├── model-manager/
│   └── report-publisher/
├── strategist/
│   ├── competitor-watch/
│   ├── ga4-anomaly-review/
│   ├── lagging-analysis/
│   ├── weekly-growth-review/
│   ├── search-console-opportunity-miner/
│   ├── landing-page-audit/
│   ├── biolastic-strategist-master/
│   └── deerflow-research/
├── ads/
│   ├── roi-review/
│   ├── facebook-ads-sanity-check/
│   ├── campaign-diagnosis/
│   ├── creative-fatigue-check/
│   ├── audience-overlap-check/
│   ├── social-media-poster/
│   └── utm-manager/
├── health/
│   ├── health-monitor/
│   ├── mcp-health-check/
│   ├── service-health-check/
│   ├── browser-health-check/
│   ├── backup-verification/
│   ├── cron-verification/
│   ├── incident-retry/
│   └── 403-watchdog/
├── procurement/
│   ├── abandoned-cart-recovery/
│   ├── sample-kit-followup/
│   ├── google-workspace-ops/
│   ├── vendor-research/
│   ├── quote-leakage-review/
│   └── procurement-report/
└── community/
    ├── community-inbox-monitor/
    ├── comment-monitor/
    ├── dm-triage/
    ├── reply-draft/
    ├── sentiment-route/
    └── review-request/

Every skill must declare allowed_agents and must fail closed if another agent tries to call it directly. Main can request execution through routing, but Main does not mount specialist skill folders by default. That is the cleanest way to enforce your “only required skills per agent” rule.

6. Telegram routing

Use one Telegram bot and these six groups:

Main: -1003880137437
Strategist: -5054852441
Ads: -5051733606
Health: -5163424731
Procurements: -5120044386
Community: -5240331279

Routing rules:

messages from Main go to main
messages from Strategist go to strategist
messages from Ads go to ads
messages from Health go to health
messages from Procurements go to procurement
messages from Community go to community
no agent-to-agent direct chat
all escalation summaries go back through Main

Message header stays:

[REPORT|ALERT|APPROVAL] [HIGH|MED|LOW] [SKILL] [DATE/TIME IST]

That matches the uploaded operating model.

7. Browser and desktop access

Hermes runs as Linux user biolastic and uses the normal Ubuntu desktop session.

Required browser model:

visible browser, not headless
persistent profile under /home/biolastic/hermes/browser/profile/
downloads under /home/biolastic/hermes/browser/downloads/
screenshots under /home/biolastic/hermes/browser/screenshots/
session state reused across restarts

Competitor research and 403-sensitive browsing should use Camoufox-style anti-detection handling because the uploaded rules explicitly require stealth browsing to avoid 403 WAF blocking.

8. Root access model

Hermes itself runs as biolastic, not root.

Root-required actions must go through wrapper scripts in:

/home/biolastic/hermes/bin/root-bridge/

Examples:

svc-restart
pkg-install
fix-perms
journal-read
backup-run
network-diagnose
browser-repair
dns-check

sudoers should grant passwordless execution only to those wrappers, not unrestricted shell escalation. Every root action appends to:

/home/biolastic/hermes/ops/logs/root-actions.log

This keeps full capability while preserving runtime ownership under biolastic.

9. MCP and integration ownership

Mount MCPs only where needed.

Main
read summaries from all agents
optional read-only access to all MCP outputs
no routine direct crawling
Strategist
browser
web search
GA4/Search Console
DeerFlow
optional Meta read access for cross-source comparison
Ads
Meta Ads
GA4 read access
Postiz
report publisher
Health
service checks
MCP health checks
browser/runtime checks
system diagnostics
Procurement
Order/Biolastic API
Gmail
Sheets/Drive/Calendar
vendor web research
Community
Facebook/Instagram session tools
reply drafting
review and engagement tracking

This keeps tool scope aligned with the uploaded task and role definitions.

10. Model routing

Keep the uploaded tier logic, but apply it per agent and per skill:

PRO for Main orchestration, Strategist synthesis, Ads diagnosis
FLASH for routine monitoring and fast responses
LITE for crawling and cheap checks
ERC/Fallback for failover when primaries fail

Recommended runtime assignments:

Main: PRO first
Strategist: LITE/FLASH for crawl, PRO for synthesis
Ads: PRO for diagnosis, FLASH for sanity checks
Health: FLASH/LITE only
Procurement: FLASH/LITE first
Community: FLASH first

Fallback must remain sequential, exactly as in the uploaded material.

11. Task schedule with narrowed ownership

Use this as the live schedule.

Daily 08:30 IST
Main: lead-triage
Strategist: ga4-anomaly-review
Strategist: competitor-watch
Strategist: lagging-analysis
Daily 11:00 IST
Procurement: sample-kit-followup
Procurement: abandoned-cart-recovery
Procurement: quote-leakage-review
Daily 13:00 IST
Ads: facebook-ads-sanity-check
Ads: creative-fatigue-check
Ads: audience-overlap-check
Daily 16:30 IST
Strategist: search-console-opportunity-miner
Strategist: landing-page-audit
Daily 19:30 IST
Ads: roi-review
Main: daily-marketing-report
Weekly Monday 08:00 IST
Strategist: weekly-growth-review
Strategist: competitor-watch
Strategist: state-coverage-review
Event-triggered
Ads: campaign-diagnosis
Main: custom-print-brief
Health: incident checks and retries
Procurement: recovery flows
Community: enquiry/complaint routing

This schedule is directly based on the uploaded task suite, but with ownership tightened so Main no longer pulls specialist skills itself.

12. Artifact-driven workflow

Every job must follow this exact pattern:

read task state from ops/tasks/<task>.md
load only the owning agent’s skill
call only that skill’s allowed MCPs/tools
write output to ops/reports/ or ops/briefs/
update task state
post result to the agent’s Telegram group
post summary/approval note to Main if required

That artifact-first model is one of the strongest parts of the uploaded blueprint and should stay exactly as-is.

13. Small and effective AGENTS.md

Use this file at:

/home/biolastic/hermes/AGENTS.md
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

This small file is enough because the detailed role, skill, and schedule data lives in the agent files and task files.

14. Small memory files

Use these five small files only.

/home/biolastic/hermes/memory/implemented.md
# Implemented

## Format
- item:
- date:
- owner:
- files:
- status:
- note:

## Entries
- item: single-runtime folder structure
  date: YYYY-MM-DD
  owner: setup
  files: /home/biolastic/hermes/*
  status: done
  note: base structure created
/home/biolastic/hermes/memory/planned.md
# Planned

## Format
- item:
- priority:
- owner:
- depends_on:
- target:
- note:

## Entries
- item: telegram routing
  priority: high
  owner: main
  depends_on: bot token, group ids
  target: YYYY-MM-DD
  note: one bot, six groups
/home/biolastic/hermes/memory/work-done.md
# Work Done

## Format
- date:
- agent:
- task:
- result:
- files_changed:
- next_step:

## Entries
- date: YYYY-MM-DD HH:MM IST
  agent: health
  task: runtime check
  result: passed
  files_changed: none
  next_step: continue monitoring
/home/biolastic/hermes/memory/decisions.md
# Decisions

- date: YYYY-MM-DD
  decision: single runtime only
  reason: simpler deployment and maintenance

- date: YYYY-MM-DD
  decision: agent-specific skill ownership
  reason: lower confusion and tighter control
/home/biolastic/hermes/memory/blockers.md
# Blockers

- date:
- blocker:
- impact:
- owner:
- unblock_action:
- status:

These files stay intentionally small, human-readable, and append-only. They give Hermes short-term operational memory without turning the repo into a messy knowledge dump.

15. Agent file pattern

Each agent gets one short file in /home/biolastic/hermes/agents/.

Example for agents/strategist.md:

# strategist

## Role
Research, competitor intelligence, GA4/Search Console analysis, long-horizon strategy.

## Allowed skills
- competitor-watch
- ga4-anomaly-review
- lagging-analysis
- weekly-growth-review
- search-console-opportunity-miner
- landing-page-audit
- biolastic-strategist-master
- deerflow-research

## Allowed tools
- browser
- web search
- GA4/Search Console
- DeerFlow
- report publisher

## Not allowed
- cart recovery
- direct publishing
- root actions
- procurement actions

Repeat the same small pattern for all six agents.

16. Permissions file

Create:

/home/biolastic/hermes/config/permissions.yaml

Use this pattern:

agents:
  main:
    skills:
      - lead-triage
      - daily-marketing-report
      - custom-print-brief
      - command-router
      - approval-manager
      - task-rerun
      - model-manager
      - report-publisher

  strategist:
    skills:
      - competitor-watch
      - ga4-anomaly-review
      - lagging-analysis
      - weekly-growth-review
      - search-console-opportunity-miner
      - landing-page-audit
      - biolastic-strategist-master
      - deerflow-research

  ads:
    skills:
      - roi-review
      - facebook-ads-sanity-check
      - campaign-diagnosis
      - creative-fatigue-check
      - audience-overlap-check
      - social-media-poster
      - utm-manager

  health:
    skills:
      - health-monitor
      - mcp-health-check
      - service-health-check
      - browser-health-check
      - backup-verification
      - cron-verification
      - incident-retry
      - 403-watchdog

  procurement:
    skills:
      - abandoned-cart-recovery
      - sample-kit-followup
      - google-workspace-ops
      - vendor-research
      - quote-leakage-review
      - procurement-report

  community:
    skills:
      - community-inbox-monitor
      - comment-monitor
      - dm-triage
      - reply-draft
      - sentiment-route
      - review-request

This file is the enforcement point for your “only required skills per agent” rule.

17. Implementation phases
Phase 1 — filesystem and runtime
create /home/biolastic/hermes
create all subfolders
create AGENTS.md, SOUL.md, RULES.md
create memory files
create agent files
create permissions config
Phase 2 — Hermes core
install Hermes under /home/biolastic/hermes
point runtime to single config root
load one runtime only
disable unused multi-profile scaffolding
Phase 3 — skill separation
move skills into per-agent folders
add allowed_agents to every skill
remove shared unrestricted skill mounting
add router checks so agent mismatch fails closed
Phase 4 — Telegram
configure one bot
map six groups
enforce group-to-agent routing
add Main-only approval handling
Phase 5 — MCP wiring
Strategist: browser, GA4/SC, DeerFlow
Ads: Meta, GA4 read, Postiz
Procurement: Order API, Gmail, Sheets
Health: health probes
Community: social session tools
Phase 6 — browser and desktop
set visible browser session
store profile under /home/biolastic/hermes/browser/profile
verify downloads/uploads/screenshots
enable Camoufox-style stealth where needed
Phase 7 — root bridge
create wrapper scripts
lock sudoers to wrappers only
log all privileged actions
Phase 8 — schedule and rollout
load cron schedules
test each agent only with its own skills
test Telegram routing
test failure and retry paths
go live
18. Final state

When finished, the runtime should look like this:

one Hermes runtime
one Linux user: biolastic
all project files under /home/biolastic/*
one Telegram bot
six logical agents
each agent has only its own skills
Main orchestrates but does not mount all skills
artifacts always written to files first
visible desktop browser with persistent state
controlled root access through wrappers
small AGENTS.md
small memory files for implemented, planned, work-done, decisions, and blockers
