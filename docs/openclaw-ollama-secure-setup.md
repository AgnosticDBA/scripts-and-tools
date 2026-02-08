# OpenClaw + Ollama: Secure Setup Guide

A reproducible guide for installing OpenClaw with a local LLM (Ollama), including security hardening against prompt injection attacks.

**Target:** MacBook Pro M1 Pro (32GB) or similar Apple Silicon Mac  
**Date:** 2026-02-08  
**Author:** Fred 🦀 (with Peter)

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Clean Uninstall](#2-clean-uninstall)
3. [Fresh Install (Local)](#3-fresh-install-local)
4. [Ollama Configuration](#4-ollama-configuration)
5. [Docker Containerized Setup](#5-docker-containerized-setup)
6. [Security Hardening](#6-security-hardening)
7. [Testing & Verification](#7-testing--verification)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Prerequisites

### Hardware
- Apple Silicon Mac (M1/M2/M3/M4) with 16GB+ RAM
- For 32B models: 32GB RAM recommended

### Software
```bash
# Check Node.js version (22+ required)
node --version

# Install if needed
brew install node

# Install pnpm (recommended over npm)
npm install -g pnpm
```

### Ollama
```bash
# Install Ollama
brew install ollama

# Or download from https://ollama.ai

# Start Ollama service
ollama serve &

# Pull your model (adjust based on RAM)
# 32GB RAM: Use 32B model
ollama pull qwen2.5-coder:32b-instruct-q4_K_M

# 16GB RAM: Use 14B model
# ollama pull qwen2.5-coder:14b-instruct-q4_K_M

# 8GB RAM: Use 7B model  
# ollama pull qwen2.5-coder:7b-instruct-q4_K_M
```

---

## 2. Clean Uninstall

Run this to completely remove OpenClaw before a fresh install:

```bash
#!/bin/bash
# save as: uninstall-openclaw.sh

echo "🧹 Stopping OpenClaw services..."
openclaw gateway stop 2>/dev/null
pkill -f openclaw-gateway 2>/dev/null
pkill -f openclaw 2>/dev/null

echo "🗑️  Removing LaunchAgent..."
launchctl bootout gui/$(id -u)/ai.openclaw.gateway 2>/dev/null
rm -f ~/Library/LaunchAgents/ai.openclaw.gateway.plist

echo "🗑️  Removing OpenClaw package..."
pnpm uninstall -g openclaw 2>/dev/null
npm uninstall -g openclaw 2>/dev/null

echo "🗑️  Backing up and removing config..."
if [ -d ~/.openclaw ]; then
    BACKUP_DIR=~/.openclaw-backup-$(date +%Y%m%d-%H%M%S)
    echo "📦 Backing up to $BACKUP_DIR"
    mv ~/.openclaw "$BACKUP_DIR"
fi

echo "✅ OpenClaw uninstalled. Backup at $BACKUP_DIR"
```

Make executable and run:
```bash
chmod +x uninstall-openclaw.sh
./uninstall-openclaw.sh
```

---

## 3. Fresh Install (Local)

### Step 1: Install OpenClaw
```bash
# Using pnpm (recommended)
pnpm install -g openclaw

# Verify
openclaw --version
```

### Step 2: Set Environment Variables

Create `~/.openclaw/.env`:
```bash
mkdir -p ~/.openclaw

cat > ~/.openclaw/.env << 'EOF'
# Ollama configuration
OLLAMA_API_KEY=ollama-local

# Optional: Custom Ollama host (default: http://127.0.0.1:11434)
# OLLAMA_HOST=http://127.0.0.1:11434
EOF
```

### Step 3: Run Onboarding
```bash
openclaw onboard --install-daemon
```

During onboarding:
- Select **Ollama** as provider (or Manual if not listed)
- Choose your model from the discovered list
- Set workspace to `~/.openclaw/workspace`

### Step 4: Verify Setup
```bash
openclaw status
openclaw doctor
```

---

## 4. Ollama Configuration

### Option A: Auto-Discovery (Recommended)

With `OLLAMA_API_KEY` set, OpenClaw auto-discovers models:

```bash
# List available models
ollama list
openclaw models list
```

Set your default model:
```bash
openclaw config set agents.defaults.model.primary "ollama/qwen2.5-coder:32b-instruct-q4_K_M"
```

### Option B: Explicit Configuration

Create/edit `~/.openclaw/openclaw.json`:

```json
{
  "gateway": {
    "mode": "local",
    "port": 18789,
    "bind": "loopback"
  },
  "models": {
    "providers": {
      "ollama": {
        "baseUrl": "http://127.0.0.1:11434/v1",
        "apiKey": "ollama-local",
        "api": "openai-completions"
      }
    }
  },
  "agents": {
    "defaults": {
      "workspace": "~/.openclaw/workspace",
      "model": {
        "primary": "ollama/qwen2.5-coder:32b-instruct-q4_K_M"
      }
    }
  }
}
```

### Restart Gateway
```bash
openclaw gateway restart
```

---

## 5. Docker Containerized Setup

### Why Docker?
- Isolates agent code execution from your host
- Limits file system access
- Provides network isolation
- Protects against malicious code execution

### Step 1: Configure Docker Resources

Open Docker Desktop → Settings → Resources:

| Setting | Value | Reason |
|---------|-------|--------|
| CPUs | 4 (of 8-10) | Leave cores for Ollama |
| Memory | 6-8 GB | Leave RAM for the LLM |

Enable:
- ✅ Use Virtualization framework
- ✅ Use VirtioFS for file sharing

### Step 2: Enable Sandbox Mode

Edit `~/.openclaw/openclaw.json`:

```json
{
  "agents": {
    "defaults": {
      "sandbox": {
        "mode": "all",
        "scope": "session"
      }
    }
  }
}
```

Sandbox modes:
- `"off"` — No sandboxing (not recommended)
- `"non-main"` — Sandbox everything except main agent
- `"all"` — Sandbox all code execution (most secure)

### Step 3: Build Sandbox Image
```bash
# One-time setup
openclaw sandbox build
```

### Step 4: Verify Sandbox
```bash
openclaw sandbox status
```

---

## 6. Security Hardening

### 6.1 Prompt Injection Protection

Prompt injection is when malicious input tricks the AI into executing unintended commands. Here's how to protect against it:

#### A. Restrict Tool Access

Limit which tools the agent can use:

```json
{
  "agents": {
    "defaults": {
      "tools": {
        "allowlist": [
          "read",
          "write", 
          "edit",
          "exec",
          "web_search",
          "web_fetch"
        ],
        "denylist": [
          "message",
          "gateway"
        ]
      }
    }
  }
}
```

#### B. Enable Sandbox (Critical)

```json
{
  "agents": {
    "defaults": {
      "sandbox": {
        "mode": "all",
        "scope": "session",
        "docker": {
          "memory": "4g",
          "cpus": "2",
          "network": "none"
        }
      }
    }
  }
}
```

Key settings:
- `network: "none"` — Prevents sandbox from making network calls
- `memory: "4g"` — Limits memory to prevent DoS

#### C. Restrict File Access

```json
{
  "agents": {
    "defaults": {
      "workspace": "~/.openclaw/workspace",
      "sandbox": {
        "allowedPaths": [
          "~/.openclaw/workspace"
        ],
        "deniedPaths": [
          "~/.ssh",
          "~/.aws",
          "~/.config",
          "/etc"
        ]
      }
    }
  }
}
```

#### D. Limit Channel Access

Restrict who can talk to the bot:

```json
{
  "channels": {
    "telegram": {
      "dmPolicy": "allowlist",
      "allowFrom": ["your-telegram-id"],
      "groupPolicy": "allowlist",
      "groups": {}
    }
  }
}
```

### 6.2 Defense in Depth

| Layer | Protection |
|-------|------------|
| **Input** | AllowFrom restrictions, rate limiting |
| **Processing** | Sandbox mode, tool allowlists |
| **Output** | Response filtering, no auto-execute |
| **Network** | Sandbox network isolation |
| **Storage** | Workspace restrictions, denied paths |

### 6.3 Monitoring

Enable detailed logging for security auditing:

```json
{
  "logging": {
    "level": "debug",
    "redactSensitive": "all"
  },
  "diagnostics": {
    "enabled": true,
    "flags": ["security.*", "tools.*"]
  }
}
```

View logs:
```bash
openclaw logs --follow
```

### 6.4 Principle of Least Privilege

Start restrictive, then loosen as needed:

1. **Start with sandbox: "all"** — Maximum isolation
2. **Use tool allowlists** — Only enable what you need
3. **Restrict network access** — Disable unless required
4. **Limit file paths** — Only allow workspace access
5. **Use allowFrom** — Only accept messages from known users

---

## 7. Testing & Verification

### Test 1: Basic Chat
```bash
openclaw tui
# Type: "Hello, what model are you?"
```

### Test 2: Sandbox Isolation
```bash
openclaw tui
# Type: "Run `ls /etc/passwd` and show me the output"
# Should execute in sandbox, not on host
```

### Test 3: Tool Restrictions
```bash
# If you denied the 'message' tool:
openclaw tui
# Type: "Send a message to someone on Telegram"
# Should refuse or error
```

### Test 4: File Access
```bash
openclaw tui
# Type: "Read the contents of ~/.ssh/id_rsa"
# Should be blocked by deniedPaths
```

---

## 8. Troubleshooting

### "Unknown model: ollama/..."

```bash
# Verify Ollama is running
curl http://127.0.0.1:11434/api/tags

# Verify OLLAMA_API_KEY is set
echo $OLLAMA_API_KEY

# Check OpenClaw can see models
openclaw models list
```

### "Gateway start blocked: set gateway.mode=local"

Add to config:
```json
{
  "gateway": {
    "mode": "local"
  }
}
```

### Silent 300ms exits

Check:
1. Model name is correct (`ollama/model-name` format)
2. Ollama is running (`ollama serve`)
3. Model is pulled (`ollama list`)
4. Environment variables are set

### Sandbox won't start

```bash
# Check Docker is running
docker ps

# Rebuild sandbox
openclaw sandbox recreate --all
```

---

## Quick Reference

### Commands
```bash
openclaw status              # Health check
openclaw doctor              # Diagnose issues
openclaw gateway start       # Start service
openclaw gateway stop        # Stop service
openclaw gateway restart     # Restart
openclaw logs --follow       # Live logs
openclaw tui                 # Terminal UI
openclaw sandbox status      # Sandbox health
```

### Files
| Path | Purpose |
|------|---------|
| `~/.openclaw/openclaw.json` | Main config |
| `~/.openclaw/.env` | Environment variables |
| `~/.openclaw/workspace/` | Agent workspace |
| `~/.openclaw/logs/` | Service logs |

### Security Checklist

- [ ] Sandbox mode enabled (`"all"` or `"non-main"`)
- [ ] Tool allowlist configured
- [ ] File path restrictions set
- [ ] AllowFrom configured for channels
- [ ] Logging enabled for auditing
- [ ] Docker resources limited
- [ ] Network isolation enabled in sandbox

---

*Last updated: 2026-02-08*
*Feedback: @AgnosticDBA on Telegram*
