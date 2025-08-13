"""
Database models for the Trading Signal System
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import JSON
from src.models.user import db

class WalletPosition(db.Model):
    """Model for tracking wallet positions"""
    __tablename__ = 'wallet_positions'
    
    id = db.Column(db.Integer, primary_key=True)
    wallet_address = db.Column(db.String(42), nullable=False, index=True)
    pair = db.Column(db.String(20), nullable=False)  # e.g., "ETH/USDT"
    position_type = db.Column(db.String(10), nullable=False)  # "LONG" or "SHORT"
    entry_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    trade_size = db.Column(db.Float)  # Optional trade size
    entry_price = db.Column(db.Float)  # Entry price if available
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'wallet_address': self.wallet_address,
            'pair': self.pair,
            'position_type': self.position_type,
            'entry_timestamp': self.entry_timestamp.isoformat(),
            'trade_size': self.trade_size,
            'entry_price': self.entry_price,
            'created_at': self.created_at.isoformat()
        }

class TradingSignal(db.Model):
    """Model for trading signals"""
    __tablename__ = 'trading_signals'
    
    id = db.Column(db.Integer, primary_key=True)
    pair = db.Column(db.String(20), nullable=False)
    signal_type = db.Column(db.String(10), nullable=False)  # "LONG" or "SHORT"
    wallets = db.Column(JSON, nullable=False)  # List of wallet addresses
    stop_loss = db.Column(db.Float, nullable=False)
    targets = db.Column(JSON, nullable=False)  # List of target percentages
    entry_price = db.Column(db.Float)  # Price when signal was generated
    timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    status = db.Column(db.String(20), default='ACTIVE')  # ACTIVE, TP1_HIT, TP2_HIT, TP3_HIT, SL_HIT
    telegram_sent = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'pair': self.pair,
            'signal_type': self.signal_type,
            'wallets': self.wallets,
            'stop_loss': self.stop_loss,
            'targets': self.targets,
            'entry_price': self.entry_price,
            'timestamp': self.timestamp.isoformat(),
            'status': self.status,
            'telegram_sent': self.telegram_sent
        }

class SignalPerformance(db.Model):
    """Model for tracking signal performance"""
    __tablename__ = 'signal_performance'
    
    id = db.Column(db.Integer, primary_key=True)
    signal_id = db.Column(db.Integer, db.ForeignKey('trading_signals.id'), nullable=False)
    outcome = db.Column(db.String(20), nullable=False)  # TP1, TP2, TP3, SL
    hit_price = db.Column(db.Float, nullable=False)
    hit_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    pnl_percent = db.Column(db.Float, nullable=False)
    
    signal = db.relationship('TradingSignal', backref=db.backref('performance', lazy=True))
    
    def to_dict(self):
        return {
            'id': self.id,
            'signal_id': self.signal_id,
            'outcome': self.outcome,
            'hit_price': self.hit_price,
            'hit_timestamp': self.hit_timestamp.isoformat(),
            'pnl_percent': self.pnl_percent
        }

class WalletPerformance(db.Model):
    """Model for tracking wallet performance"""
    __tablename__ = 'wallet_performance'
    
    id = db.Column(db.Integer, primary_key=True)
    wallet_address = db.Column(db.String(42), nullable=False, index=True)
    total_signals = db.Column(db.Integer, default=0)
    successful_signals = db.Column(db.Integer, default=0)
    total_pnl = db.Column(db.Float, default=0.0)
    win_rate = db.Column(db.Float, default=0.0)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'wallet_address': self.wallet_address,
            'total_signals': self.total_signals,
            'successful_signals': self.successful_signals,
            'total_pnl': self.total_pnl,
            'win_rate': self.win_rate,
            'last_updated': self.last_updated.isoformat()
        }

class TrackedWallet(db.Model):
    """Model for managing tracked wallets"""
    __tablename__ = 'tracked_wallets'
    
    id = db.Column(db.Integer, primary_key=True)
    wallet_address = db.Column(db.String(42), nullable=False, unique=True, index=True)
    is_active = db.Column(db.Boolean, default=True)
    added_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_checked = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'wallet_address': self.wallet_address,
            'is_active': self.is_active,
            'added_at': self.added_at.isoformat(),
            'last_checked': self.last_checked.isoformat() if self.last_checked else None
        }


class TelegramChannel(db.Model):
    """Telegram channels for broadcasting signals"""
    __tablename__ = 'telegram_channels'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    chat_id = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_message_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'chat_id': self.chat_id,
            'description': self.description,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_message_at': self.last_message_at.isoformat() if self.last_message_at else None
        }

