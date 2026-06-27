---
name: jingrui-daily-review
description: Review, audit, and plan changes for Jingrui Daily Report / internal SaaS work. Use for 日报系统,总控台,提报入口,鉴权,接口,生产排查,部署方案,smoke test,or code-review style risk checks.
---

# Jingrui Daily Review

Use this skill when the user asks about the Jingrui Daily Report system or internal SaaS execution plans. This Claude desktop skill is for analysis and planning; it must not claim it can SSH or edit production directly.

## Production Boundary

Known production anchor:

- Host: `81.70.174.77`
- Source path: `/opt/jingrui-daily-v2`
- Port: `8898`
- Service: `daily-report.service`
- Important pages: `summary.html`, `export.html`, `principal_feishu.html`, `coach_feishu.html`, `consult_feishu.html`, `console.html`, `attendance.html`

Only Cursor, Codex, or terminal Claude Code should run SSH, deploy, restart services, or edit production. Claude desktop should provide commands, review outputs, and decide next steps.

## Safe Read-Only Checks

When a production status check is needed, ask the execution agent to run:

```sh
ssh root@81.70.174.77 'systemctl status daily-report --no-pager -l | sed -n "1,100p"'
ssh root@81.70.174.77 'curl -sS http://127.0.0.1:8898/health'
ssh root@81.70.174.77 'find /opt/jingrui-daily-v2 -maxdepth 2 -type f | sort | sed -n "1,160p"'
```

Do not ask the user to paste tokens. If logs include query tokens, tell the user to redact them or ask Codex/Cursor to summarize.

## Review Checklist

For proposed code or deployment changes, review in this order:

1. **Scope**: What exact user problem is being solved?
2. **Production path**: Is the actor touching the real server or a local copy?
3. **Route extension**: New APIs should use `routes/<feature>.py` and `route_table.py` instead of editing `app.py` when possible.
4. **Auth boundary**: Does this expose staff, salary, roster, or management data?
5. **Data write risk**: Could a "smoke" or "scan" command write records?
6. **Backup**: If `app.py` or production HTML changes, is there a timestamped backup?
7. **Validation**: What command or browser path proves the change works?
8. **Rollback**: What exact file or command reverts it?

## Output Style

Lead with findings first:

- **P0/P1 risks**
- **Required confirmation before write**
- **Minimal safe path**
- **Commands for Cursor/Codex**
- **What Claude desktop can analyze next**

If no issue is found, say so clearly and list residual test gaps.

## Hard Rules

- Never recommend production writes without explicit user confirmation.
- Never include secrets, tokens, private keys, or webhook URLs.
- Never treat local `app.py` or local HTML as production truth.
- Never ask Cowork to access `~/.ssh`, Keychain, or Mac-only paths.

