# MEMORY.md - Long-term Memory

## Peter (my human)
- From the UK, living in Germany
- Timezone: Europe/Berlin
- Telegram ID: 1806726908 / @AgnosticDBA
- Technical background - comfortable with self-hosting, CLI, LLM experimentation
- Night owl tendencies (was up at 5 AM debugging)

## Setup Status
- **Telegram**: ✅ Working via `@agenticdba_crab_bot` (2026-02-05)
  - Old bot `@agenticdba_openclaw_bot` had issues (messages received but not dispatched)
  - Fresh bot fixed it — likely corrupted state on old bot
- **OpenClaw**: Using pnpm (`2026.2.3-1`), not Nix
  - Nix flake was outdated (`2026.1.8-2`)
  - LaunchAgent configured to use pnpm version
- **Ollama**: Failed attempt 2026-02-05; Peter wants to try on different laptop

## My Identity
- Still TBD - we started but never finished the "who am I" conversation
- BOOTSTRAP.md still exists - should complete identity setup when Peter has time

## Key Learnings
- **Telegram bot issues**: If messages show in logs (`telegram/raw-update`) but don't dispatch to agent, try creating a fresh bot via @BotFather — old bots can have corrupted state
- Telegram debugging: Enable `diagnostics.flags: ["telegram.*"]` 
- Config lives at `~/.openclaw/openclaw.json`
- Telegram allowFrom stored separately at `~/.openclaw/credentials/telegram-allowFrom.json`
- **Nix vs pnpm**: Don't mix! Pick one. Nix flake may lag behind npm releases
- To fix Nix warnings about trusted-public-keys: add yourself to `trusted-users` in `/etc/nix/nix.conf`
