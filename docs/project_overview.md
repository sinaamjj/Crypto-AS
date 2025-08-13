# Trading Signal System - Project Overview

## Project Goal
Design a complete system to monitor on-chain trading activity of specific wallets and generate buy/sell signals based on collective behavior in Perpetual (Perp) markets.

## Architecture Overview

### Backend (Flask)
- **Location**: `/backend/src/`
- **Framework**: Flask with SQLAlchemy
- **Database**: SQLite (for development), PostgreSQL (for production)
- **Modules**:
  - `wallet_tracker`: Monitor wallet activities on Hypurrscan
  - `signal_engine`: Detect trading signals based on collective behavior
  - `kucoin_api`: Integration with KuCoin API for price data
  - `telegram_bot`: Send notifications via Telegram
  - `performance_tracker`: Track and analyze signal performance

### Frontend (React)
- **Location**: `/frontend/`
- **Framework**: React.js with modern UI components
- **Features**: Admin panel for configuration and monitoring

### Database Schema
- `wallet_positions`: Track individual wallet trades
- `trading_signals`: Store generated signals
- `signal_performance`: Track signal outcomes
- `wallet_performance`: Aggregate wallet statistics
- `tracked_wallets`: Manage wallet list

## Key Features

### 1. Wallet Activity Tracking
- Monitor specified wallets on Hypurrscan.io
- Track position type (Long/Short), pair, entry time, and trade size
- Store all data in structured database

### 2. Signal Generation
- Configurable parameters (N wallets, T minutes)
- Generate signals when N+ wallets trade same pair within T minutes
- Include stop-loss and take-profit levels

### 3. Price Monitoring
- KuCoin API integration for real-time prices
- Track signal performance automatically
- Backtest historical performance

### 4. Telegram Notifications
- Formatted signal alerts
- Commands: /active_signals, /last_trades, /wallet_ranking
- Real-time updates on TP/SL hits

### 5. Admin Dashboard
- View active/closed signals
- Manage wallet list
- Configure system parameters
- Performance analytics

## Configuration Parameters
- `wallet_count`: Minimum wallets for signal (default: 5)
- `time_window_min`: Detection timeframe (default: 10 minutes)
- `default_sl_percent`: Stop loss percentage (default: -2.5%)
- `tps_percent`: Target profit levels (default: [2.0, 3.5, 5.0])

## Deployment Strategy
- **Development**: Local Flask + React
- **Production**: Cloudflare Workers + Pages + D1
- **CI/CD**: GitHub Actions
- **Monitoring**: Built-in performance tracking

## Initial Wallet List
```
0xecb63caa47c7c4e77f60f1ce858cf28dc2b82b00
0x00c511ab1b583f4efab3608d0897d377c4de47a6
0x023a3d058020fb76cca98f01b3c48c8938a22355
0x2ba553d9f990a3b66b03b2dc0d030dfc1c061036
0x7b7f72a28fe109fa703eeed7984f2a8a68fedee2
0x183d0567c33e7591c22540e45d2f74730b42a0ca
```

## Development Phases
1. ✅ Project Setup & Planning
2. ✅ Environment & Structure Setup
3. 🔄 Wallet Activity Tracker
4. ⏳ Signal Detection Engine
5. ⏳ KuCoin API Integration
6. ⏳ Telegram Bot
7. ⏳ Frontend Admin Panel
8. ⏳ Performance Tracker
9. ⏳ Integration & Testing
10. ⏳ Cloudflare Deployment
11. ⏳ Documentation & Review

