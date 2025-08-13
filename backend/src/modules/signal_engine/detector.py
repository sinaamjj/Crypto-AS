"""
Signal Detection Engine
Analyzes wallet positions and generates trading signals based on collective behavior
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from collections import defaultdict
from sqlalchemy import and_

from src.models.trading import WalletPosition, TradingSignal, db
from src.config.settings import trading_config

logger = logging.getLogger(__name__)

class SignalDetector:
    """Main signal detection service"""
    
    def __init__(self):
        self.wallet_count_threshold = trading_config.wallet_count
        self.time_window_minutes = trading_config.time_window_min
        self.default_sl_percent = trading_config.default_sl_percent
        self.target_percentages = trading_config.tps_percent
    
    def update_config(self, wallet_count: int = None, time_window: int = None, 
                     sl_percent: float = None, tp_percentages: List[float] = None):
        """Update signal detection configuration"""
        if wallet_count is not None:
            self.wallet_count_threshold = wallet_count
        if time_window is not None:
            self.time_window_minutes = time_window
        if sl_percent is not None:
            self.default_sl_percent = sl_percent
        if tp_percentages is not None:
            self.target_percentages = tp_percentages
        
        logger.info(f"Updated config: wallets={self.wallet_count_threshold}, "
                   f"window={self.time_window_minutes}min, sl={self.default_sl_percent}%, "
                   f"tp={self.target_percentages}")
    
    def detect_signals(self) -> List[Dict]:
        """
        Detect trading signals based on recent wallet positions
        Returns list of detected signals
        """
        try:
            # Get recent positions within the time window
            cutoff_time = datetime.utcnow() - timedelta(minutes=self.time_window_minutes)
            
            recent_positions = WalletPosition.query.filter(
                WalletPosition.entry_timestamp >= cutoff_time
            ).all()
            
            if not recent_positions:
                logger.info("No recent positions found for signal detection")
                return []
            
            # Group positions by pair and position type
            position_groups = self._group_positions_by_pair_and_type(recent_positions)
            
            # Detect signals for each group
            detected_signals = []
            for (pair, position_type), positions in position_groups.items():
                signal = self._analyze_position_group(pair, position_type, positions)
                if signal:
                    detected_signals.append(signal)
            
            logger.info(f"Detected {len(detected_signals)} signals")
            return detected_signals
            
        except Exception as e:
            logger.error(f"Error detecting signals: {str(e)}")
            return []
    
    def _group_positions_by_pair_and_type(self, positions: List[WalletPosition]) -> Dict:
        """Group positions by trading pair and position type"""
        groups = defaultdict(list)
        
        for position in positions:
            key = (position.pair, position.position_type)
            groups[key].append(position)
        
        return dict(groups)
    
    def _analyze_position_group(self, pair: str, position_type: str, 
                               positions: List[WalletPosition]) -> Optional[Dict]:
        """
        Analyze a group of positions for the same pair and type
        Returns signal data if criteria are met
        """
        try:
            # Check if we have enough unique wallets
            unique_wallets = set(pos.wallet_address for pos in positions)
            
            if len(unique_wallets) < self.wallet_count_threshold:
                logger.debug(f"Not enough wallets for {pair} {position_type}: "
                           f"{len(unique_wallets)} < {self.wallet_count_threshold}")
                return None
            
            # Check if this signal already exists (avoid duplicates)
            if self._signal_already_exists(pair, position_type, positions[0].entry_timestamp):
                logger.debug(f"Signal already exists for {pair} {position_type}")
                return None
            
            # Calculate average entry price (if available)
            entry_prices = [pos.entry_price for pos in positions if pos.entry_price]
            avg_entry_price = sum(entry_prices) / len(entry_prices) if entry_prices else None
            
            # Create signal data
            signal_data = {
                'pair': pair,
                'signal_type': position_type,
                'wallets': list(unique_wallets),
                'wallet_count': len(unique_wallets),
                'stop_loss': self.default_sl_percent,
                'targets': self.target_percentages.copy(),
                'entry_price': avg_entry_price,
                'timestamp': datetime.utcnow(),
                'positions': [pos.to_dict() for pos in positions]
            }
            
            logger.info(f"Generated signal: {pair} {position_type} with {len(unique_wallets)} wallets")
            return signal_data
            
        except Exception as e:
            logger.error(f"Error analyzing position group: {str(e)}")
            return None
    
    def _signal_already_exists(self, pair: str, position_type: str, 
                              reference_time: datetime) -> bool:
        """Check if a similar signal already exists recently"""
        try:
            # Check for signals in the last hour for the same pair and type
            recent_time = reference_time - timedelta(hours=1)
            
            existing_signal = TradingSignal.query.filter(
                and_(
                    TradingSignal.pair == pair,
                    TradingSignal.signal_type == position_type,
                    TradingSignal.timestamp >= recent_time
                )
            ).first()
            
            return existing_signal is not None
            
        except Exception as e:
            logger.error(f"Error checking existing signals: {str(e)}")
            return False
    
    def store_signal(self, signal_data: Dict) -> Optional[TradingSignal]:
        """Store a detected signal in the database"""
        try:
            trading_signal = TradingSignal(
                pair=signal_data['pair'],
                signal_type=signal_data['signal_type'],
                wallets=signal_data['wallets'],
                stop_loss=signal_data['stop_loss'],
                targets=signal_data['targets'],
                entry_price=signal_data.get('entry_price'),
                timestamp=signal_data['timestamp']
            )
            
            db.session.add(trading_signal)
            db.session.commit()
            
            logger.info(f"Stored signal: {signal_data['pair']} {signal_data['signal_type']} "
                       f"(ID: {trading_signal.id})")
            return trading_signal
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error storing signal: {str(e)}")
            return None
    
    def process_and_store_signals(self) -> List[TradingSignal]:
        """Detect and store new signals"""
        detected_signals = self.detect_signals()
        stored_signals = []
        
        for signal_data in detected_signals:
            stored_signal = self.store_signal(signal_data)
            if stored_signal:
                stored_signals.append(stored_signal)
        
        return stored_signals
    
    def get_active_signals(self) -> List[TradingSignal]:
        """Get all active trading signals"""
        try:
            return TradingSignal.query.filter_by(status='ACTIVE').all()
        except Exception as e:
            logger.error(f"Error getting active signals: {str(e)}")
            return []
    
    def get_recent_signals(self, hours: int = 24) -> List[TradingSignal]:
        """Get signals from the last N hours"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(hours=hours)
            return TradingSignal.query.filter(
                TradingSignal.timestamp >= cutoff_time
            ).order_by(TradingSignal.timestamp.desc()).all()
        except Exception as e:
            logger.error(f"Error getting recent signals: {str(e)}")
            return []
    
    def update_signal_status(self, signal_id: int, new_status: str) -> bool:
        """Update the status of a trading signal"""
        try:
            signal = TradingSignal.query.get(signal_id)
            if signal:
                signal.status = new_status
                db.session.commit()
                logger.info(f"Updated signal {signal_id} status to {new_status}")
                return True
            else:
                logger.warning(f"Signal {signal_id} not found")
                return False
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating signal status: {str(e)}")
            return False
    
    def get_signal_statistics(self) -> Dict:
        """Get statistics about signals"""
        try:
            total_signals = TradingSignal.query.count()
            active_signals = TradingSignal.query.filter_by(status='ACTIVE').count()
            
            recent_signals = len(self.get_recent_signals(24))
            
            # Count signals by status
            status_counts = {}
            for status in ['ACTIVE', 'TP1_HIT', 'TP2_HIT', 'TP3_HIT', 'SL_HIT']:
                count = TradingSignal.query.filter_by(status=status).count()
                status_counts[status.lower()] = count
            
            return {
                'total_signals': total_signals,
                'active_signals': active_signals,
                'recent_signals_24h': recent_signals,
                'status_breakdown': status_counts,
                'current_config': {
                    'wallet_count_threshold': self.wallet_count_threshold,
                    'time_window_minutes': self.time_window_minutes,
                    'default_sl_percent': self.default_sl_percent,
                    'target_percentages': self.target_percentages
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting signal statistics: {str(e)}")
            return {}

