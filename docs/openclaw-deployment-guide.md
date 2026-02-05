# OpenClaw Deployment Guide

A comprehensive guide for installing and managing OpenClaw using either **pnpm** (npm) or **Nix**, including instructions for switching between methods.

---

## Table of Contents

1. [Prerequisites](#prerequisites)
2. [Method 1: pnpm/npm Installation](#method-1-pnpmnpm-installation)
3. [Method 2: Nix Installation](#method-2-nix-installation)
4. [Switching Between Methods](#switching-between-methods)
5. [Verifying Your Setup](#verifying-your-setup)
6. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### For Both Methods

- **macOS** (Apple Silicon or Intel) or **Linux**
- **Node.js** 22+ (check with `node --version`)
- **Anthropic API key** or Claude subscription

### For pnpm Method

- **pnpm** installed globally: `npm install -g pnpm`

### For Nix Method

- **Nix** package manager with flakes enabled
- Recommended: [Determinate Systems Nix Installer](https://determinate.systems/posts/determinate-nix-installer)

---

## Method 1: pnpm/npm Installation

### Step 1: Install OpenClaw

```bash
# Using pnpm (recommended)
pnpm install -g openclaw

# Or using npm
npm install -g openclaw
```

### Step 2: Run Onboarding

```bash
openclaw onboard
```

Follow the prompts to:
- Set up your Anthropic API key
- Configure your workspace
- Set up channels (Telegram, WhatsApp, etc.)

### Step 3: Install the Gateway Service

```bash
# Install as a LaunchAgent (macOS) or systemd service (Linux)
openclaw gateway install

# Start the service
openclaw gateway start
```

### Step 4: Verify Installation

```bash
openclaw status
openclaw --version
```

### Updating (pnpm)

```bash
pnpm update -g openclaw
openclaw gateway restart
```

---

## Method 2: Nix Installation

### Step 1: Install Nix (if not already installed)

```bash
# Determinate Systems installer (recommended)
curl --proto '=https' --tlsv1.2 -sSf -L https://install.determinate.systems/nix | sh -s -- install
```

### Step 2: Run OpenClaw via Nix

```bash
# Run a command directly (recommended)
nix shell github:openclaw/nix-openclaw#openclaw --command openclaw onboard

# Or run the gateway
nix shell github:openclaw/nix-openclaw#openclaw --command openclaw gateway

# Or enter an interactive shell with openclaw available
nix shell github:openclaw/nix-openclaw#openclaw
openclaw onboard
```

### Step 3: Install the Gateway Service (from Nix shell)

```bash
# Enter the Nix shell first
nix shell github:openclaw/nix-openclaw#openclaw

# Then install the service
openclaw gateway install
openclaw gateway start
```

### Step 4: Verify Installation

```bash
nix shell github:openclaw/nix-openclaw#openclaw --command openclaw status
```

### Updating (Nix)

Nix flakes are pinned to specific versions. To get updates:

```bash
# Clear the flake cache and re-run
nix flake update github:openclaw/nix-openclaw
nix run github:openclaw/nix-openclaw#openclaw -- --version
```

> **Note:** The Nix flake may lag behind npm releases. Check the version before relying on new features.

---

## Switching Between Methods

### Important: Don't Mix Methods!

Running both Nix and pnpm versions simultaneously causes issues:
- Version mismatches between CLI and gateway service
- Confusing behavior and hard-to-debug problems
- Config written by one version may not work with another

### Switch from Nix → pnpm

```bash
# 1. Stop and uninstall the Nix-based service
nix shell github:openclaw/nix-openclaw#openclaw --command openclaw gateway stop
nix shell github:openclaw/nix-openclaw#openclaw --command openclaw gateway uninstall

# 2. Install OpenClaw via pnpm
pnpm install -g openclaw

# 3. Reinstall the service (now uses pnpm version)
openclaw gateway install
openclaw gateway start

# 4. Verify
openclaw --version
openclaw status
```

### Switch from pnpm → Nix

```bash
# 1. Stop and uninstall the pnpm-based service
openclaw gateway stop
openclaw gateway uninstall

# 2. Uninstall the pnpm package (optional but recommended)
pnpm uninstall -g openclaw

# 3. Enter Nix shell and install service
nix shell github:openclaw/nix-openclaw#openclaw

# Inside the shell:
openclaw gateway install
openclaw gateway start

# 4. Verify (from Nix shell)
openclaw --version
openclaw status
```

### Verify Which Version is Running

```bash
# Check CLI version
which openclaw
openclaw --version

# Check what the service is running
cat ~/Library/LaunchAgents/ai.openclaw.gateway.plist | grep -A2 "ProgramArguments"

# Check running process
ps aux | grep openclaw-gateway
```

---

## Verifying Your Setup

### Quick Health Check

```bash
openclaw status          # Overview of everything
openclaw doctor          # Diagnose issues
openclaw channels status --probe  # Test channel connectivity
```

### Check Gateway Service

```bash
# macOS
launchctl print gui/$(id -u)/ai.openclaw.gateway

# Linux
systemctl --user status openclaw-gateway
```

### Check Logs

```bash
openclaw logs --follow   # Live logs
openclaw logs --limit 100  # Recent logs
```

---

## Troubleshooting

### "Config was last written by a newer OpenClaw"

This means your CLI and gateway service are running different versions.

**Fix:**
```bash
openclaw gateway stop
openclaw gateway uninstall
openclaw gateway install
openclaw gateway start
```

### Gateway Service Shows Wrong Version

Check what binary the service is using:

```bash
cat ~/Library/LaunchAgents/ai.openclaw.gateway.plist | grep -A5 "ProgramArguments"
```

If it points to `/nix/store/...` but you want pnpm (or vice versa), reinstall:

```bash
openclaw gateway uninstall
openclaw gateway install
```

### Nix Warnings About `trusted-public-keys`

Add yourself as a trusted user:

```bash
# Edit /etc/nix/nix.conf and add:
trusted-users = root <your-username>

# Then restart nix-daemon
sudo launchctl kickstart -k system/org.nixos.nix-daemon
```

### Telegram Messages Not Dispatching

If messages appear in logs (`telegram/raw-update`) but don't reach the agent:

1. Try creating a fresh bot via @BotFather
2. Update the token in config
3. Restart gateway

See: [memory/2026-02-05.md](./memory/2026-02-05.md) for detailed debugging notes.

### Port Already in Use

```bash
# Find what's using the port
lsof -i :18789

# Kill old gateway processes
pkill -f openclaw-gateway

# Then start fresh
openclaw gateway start
```

---

## File Locations

| File | Purpose |
|------|---------|
| `~/.openclaw/openclaw.json` | Main configuration |
| `~/.openclaw/credentials/` | API keys, tokens, allowlists |
| `~/.openclaw/workspace/` | Agent workspace |
| `~/.openclaw/logs/` | Service logs |
| `~/Library/LaunchAgents/ai.openclaw.gateway.plist` | macOS service definition |
| `/tmp/openclaw/openclaw-YYYY-MM-DD.log` | Runtime logs |

---

## Quick Reference

| Task | pnpm | Nix |
|------|------|-----|
| Install | `pnpm install -g openclaw` | `nix shell github:openclaw/nix-openclaw#openclaw` |
| Run command | `openclaw <cmd>` | `nix run github:openclaw/nix-openclaw#openclaw -- <cmd>` |
| Check version | `openclaw --version` | `nix run github:openclaw/nix-openclaw#openclaw -- --version` |
| Update | `pnpm update -g openclaw` | `nix flake update` (may lag behind) |
| Install service | `openclaw gateway install` | Same (from Nix shell) |

---

*Last updated: 2026-02-05*
