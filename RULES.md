# Biolastic Rules

## 1. Filesystem
- All project data must stay under `/home/biolastic/`.
- No sensitive data in git. Use `config/secrets.env`.

## 2. Agents
- Agents MUST only call skills assigned to them in `config/permissions.yaml`.
- Main Agent manages conflicts and approvals.

## 3. Communication
- Telegram headers: `[REPORT|ALERT|APPROVAL] [HIGH|MED|LOW] [SKILL] [DATE/TIME IST]`.
- All outputs must be written to `ops/reports/` or `ops/briefs/` before being sent to Telegram.

## 4. Browsing
- Use persistent profiles.
- Stealth headers/Camoufox for competitive research.

## 5. Security
- Root access only via `bin/root-bridge/` wrappers.
- No direct `sudo` from the runtime.

## 6. Maintenance
- Log rotation for `ops/logs/` should be managed via `logrotate` to prevent disk saturation.
