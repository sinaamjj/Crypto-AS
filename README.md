# Trading Signal System

A comprehensive on-chain trading activity monitoring system that generates buy/sell signals and delivers them via Telegram. Built with Flask backend, React frontend, and designed for deployment on Cloudflare infrastructure.

## 🚀 Features

### Core Modules

1. **Wallet Activity Tracker** - Monitors wallet trades using Hypurrscan API
2. **Signal Detection Engine** - Generates buy/sell signals based on configurable parameters
3. **KuCoin API Integration** - Real-time price data and performance tracking
4. **Telegram Bot Sender** - Automated signal broadcasting to Telegram channels
5. **Frontend Admin Panel** - Modern React-based dashboard for system management
6. **Performance Tracker** - Analytics and P&L tracking for signal performance

### Key Capabilities

- ✅ Real-time wallet monitoring on Hyperliquid
- ✅ Configurable signal detection (N wallets, T timeframe)
- ✅ Automated Telegram notifications
- ✅ Performance analytics and tracking
- ✅ Modern responsive admin interface
- ✅ RESTful API architecture
- ✅ Cloudflare deployment ready

## 🏗️ Architecture

```
├── backend/                 # Flask API server
│   ├── src/
│   │   ├── modules/        # Core business logic modules
│   │   ├── routes/         # API route handlers
│   │   ├── models/         # Database models
│   │   └── config/         # Configuration management
├── frontend/               # React admin panel
│   └── trading-signal-admin/
├── cloudflare-worker/      # Cloudflare Worker deployment
└── docs/                   # Documentation
```

## 🛠️ Technology Stack

**Backend:**
- Flask (Python web framework)
- SQLAlchemy (Database ORM)
- Requests (HTTP client)
- Hypurrscan API integration
- KuCoin API integration
- Telegram Bot API

**Frontend:**
- React 18
- Vite (Build tool)
- Radix UI (Component library)
- Recharts (Data visualization)
- Tailwind CSS (Styling)

**Deployment:**
- Cloudflare Workers (Backend)
- Cloudflare Pages (Frontend)
- Cloudflare D1 (Database)

## 📋 Prerequisites

Before deployment, ensure you have:

1. **Cloudflare Account** with Workers and Pages access
2. **Telegram Bot Token** from @BotFather
3. **Node.js 18+** and **Python 3.11+**
4. **Wrangler CLI** installed globally

## 🚀 Quick Start

### 1. Local Development

```bash
# Clone and setup
git clone <repository-url>
cd trading-signal-system

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Start backend
python src/main.py

# Frontend setup (new terminal)
cd frontend/trading-signal-admin
npm install
npm run dev
```

### 2. Environment Configuration

Create `.env` files with required API keys:

**Backend (.env):**
```
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
HYPURRSCAN_API_URL=https://api.hypurrscan.io
KUCOIN_API_URL=https://api.kucoin.com
```

**Frontend (.env.production):**
```
VITE_API_BASE_URL=https://your-worker.your-subdomain.workers.dev
```

## 🌐 Cloudflare Deployment

### Step 1: Deploy Backend to Cloudflare Workers

```bash
# Navigate to worker directory
cd cloudflare-worker

# Login to Cloudflare
wrangler login

# Create D1 database
wrangler d1 create trading-signals-db

# Update wrangler.toml with your database ID
# Deploy worker
wrangler deploy
```

### Step 2: Deploy Frontend to Cloudflare Pages

```bash
# Build frontend
cd frontend/trading-signal-admin
npm run build

# Deploy to Cloudflare Pages
# Option 1: Connect GitHub repository in Cloudflare dashboard
# Option 2: Use Wrangler
wrangler pages deploy dist --project-name trading-signal-admin
```

### Step 3: Configure D1 Database

```bash
# Run database migrations
wrangler d1 execute trading-signals-db --file=../backend/migrations/init.sql
```

## 📊 API Documentation

### Wallet Tracker Endpoints

- `GET /api/tracker/wallets` - List tracked wallets
- `POST /api/tracker/wallets` - Add new wallet
- `DELETE /api/tracker/wallets/{address}` - Remove wallet
- `GET /api/tracker/statistics` - Get tracking statistics

### Signal Engine Endpoints

- `GET /api/signals/config` - Get signal configuration
- `PUT /api/signals/config` - Update signal configuration
- `POST /api/signals/detect` - Trigger signal detection
- `GET /api/signals/statistics` - Get signal statistics

### KuCoin API Endpoints

- `GET /api/kucoin/price/{symbol}` - Get current price
- `GET /api/kucoin/ticker/{symbol}` - Get ticker data
- `POST /api/kucoin/convert-symbol` - Convert symbol format
- `GET /api/kucoin/performance/summary` - Get performance summary

### Telegram Bot Endpoints

- `GET /api/telegram/config` - Get bot configuration
- `PUT /api/telegram/config` - Update bot configuration
- `GET /api/telegram/channels` - List channels
- `POST /api/telegram/channels` - Add channel
- `POST /api/telegram/send` - Send message

## 🔧 Configuration

### Signal Detection Parameters

- **N (Wallet Count):** Minimum number of wallets required for signal
- **T (Timeframe):** Time window for signal detection (minutes)
- **Stop Loss:** Default stop loss percentage
- **Take Profit:** Default take profit targets

### Telegram Settings

- **Bot Token:** Your Telegram bot token
- **Channels:** List of channel IDs for broadcasting
- **Message Template:** Customizable signal message format

## 📈 Performance Tracking

The system tracks:
- Signal success rate
- Win/Loss ratio
- Total P&L per wallet
- Performance over timeframes (24h, 7d, 30d)
- Signal outcome analysis

## 🔒 Security Considerations

- API keys stored as environment variables
- CORS configured for frontend-backend communication
- Input validation on all endpoints
- Rate limiting on external API calls

## 🐛 Troubleshooting

### Common Issues

1. **CORS Errors:** Ensure backend CORS is configured for your frontend domain
2. **API Rate Limits:** Implement proper rate limiting for external APIs
3. **Database Connection:** Verify D1 database configuration in wrangler.toml
4. **Environment Variables:** Check all required environment variables are set

### Logs and Monitoring

- Backend logs: `wrangler tail` for Worker logs
- Frontend errors: Browser developer console
- Database queries: Cloudflare dashboard D1 section

## 📝 Development Notes

### Code Structure

- **Modular Design:** Each feature is a separate module
- **RESTful APIs:** Standard HTTP methods and status codes
- **Error Handling:** Comprehensive error handling and logging
- **Type Safety:** TypeScript for frontend, type hints for Python

### Testing

- Backend: Unit tests for each module
- Frontend: Component testing with React Testing Library
- Integration: End-to-end API testing

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review Cloudflare Workers documentation

---

**Built with ❤️ for the trading community**
