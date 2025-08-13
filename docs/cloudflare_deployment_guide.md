# Cloudflare Deployment Guide

This guide explains how to deploy the Trading Signal System to Cloudflare Workers, Pages, and D1.

## Architecture Overview

- **Frontend**: React app deployed to Cloudflare Pages
- **Backend**: Python Worker deployed to Cloudflare Workers
- **Database**: D1 (SQLite-based serverless database)

## Prerequisites

1. Cloudflare account
2. Node.js installed
3. Wrangler CLI installed: `npm install -g wrangler`
4. Git repository (GitHub recommended)

## Deployment Steps

### 1. Set up D1 Database

```bash
# Create D1 database
npx wrangler d1 create trading-signal-db

# This will output database configuration to add to wrangler.toml
```

### 2. Deploy Backend (Python Worker)

The Flask backend needs to be converted to Python Worker format:

```python
# src/entry.py
from workers import Response
import json

async def on_fetch(request, env):
    # Handle different routes
    url = request.url
    method = request.method
    
    if "/api/tracker/wallets" in url:
        return handle_wallet_tracker(request, env)
    elif "/api/signals" in url:
        return handle_signals(request, env)
    elif "/api/kucoin" in url:
        return handle_kucoin(request, env)
    elif "/api/telegram" in url:
        return handle_telegram(request, env)
    else:
        return Response("Not Found", status=404)

def handle_wallet_tracker(request, env):
    # Wallet tracker logic
    pass

def handle_signals(request, env):
    # Signal detection logic
    pass

def handle_kucoin(request, env):
    # KuCoin API logic
    pass

def handle_telegram(request, env):
    # Telegram bot logic
    pass
```

### 3. Deploy Frontend (React to Pages)

```bash
# Build React app
cd frontend/trading-signal-admin
npm run build

# Deploy to Cloudflare Pages
npx wrangler pages deploy dist --project-name=trading-signal-admin
```

### 4. Configure Environment Variables

Set up environment variables in Cloudflare dashboard:
- `TELEGRAM_BOT_TOKEN`
- `KUCOIN_API_KEY` (if needed)
- `HYPURRSCAN_API_KEY` (if needed)

### 5. Database Schema Setup

```sql
-- Create tables in D1
CREATE TABLE IF NOT EXISTS wallets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    address TEXT UNIQUE NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS wallet_positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    wallet_id INTEGER,
    pair TEXT NOT NULL,
    position_type TEXT NOT NULL,
    amount REAL,
    price REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (wallet_id) REFERENCES wallets (id)
);

CREATE TABLE IF NOT EXISTS signals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pair TEXT NOT NULL,
    signal_type TEXT NOT NULL,
    wallets_count INTEGER,
    stop_loss REAL,
    targets TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS telegram_channels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_id TEXT UNIQUE NOT NULL,
    channel_name TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration Files

### wrangler.toml
```toml
name = "trading-signal-worker"
main = "src/entry.py"
compatibility_flags = ["python_workers"]
compatibility_date = "2024-03-20"

[[d1_databases]]
binding = "DB"
database_name = "trading-signal-db"
database_id = "your-database-id"

[vars]
ENVIRONMENT = "production"
```

### package.json (for Pages)
```json
{
  "name": "trading-signal-admin",
  "scripts": {
    "build": "vite build",
    "deploy": "npm run build && wrangler pages deploy dist"
  }
}
```

## Limitations and Considerations

1. **Python Workers Beta**: Python Workers are in beta, some features may be limited
2. **Cold Starts**: Serverless functions may have cold start delays
3. **Request Timeouts**: Workers have execution time limits
4. **Database Connections**: D1 uses HTTP API, not persistent connections
5. **File Storage**: No persistent file system, use R2 for file storage if needed

## Alternative Deployment Options

If Python Workers limitations are too restrictive:

1. **Convert to Node.js Worker**: Rewrite backend in JavaScript/TypeScript
2. **Use Cloudflare Tunnel**: Deploy Flask app on a server and use Cloudflare Tunnel
3. **Hybrid Approach**: Deploy critical APIs as Workers, keep complex logic on traditional hosting

## Monitoring and Debugging

- Use Wrangler logs: `wrangler tail`
- Cloudflare dashboard analytics
- D1 query logs and metrics
- Pages deployment logs

## Cost Considerations

- Workers: 100,000 requests/day free
- Pages: Unlimited static requests
- D1: 5 million reads, 100,000 writes/day free
- Additional usage charged per request/operation

