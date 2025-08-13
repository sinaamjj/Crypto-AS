"""
Performance Tracker using KuCoin API
Monitors signal performance and updates signal statuses
"""
import logging
from datetime import datetime
from typing import List, Dict, Optional
from sqlalchemy import and_

from src.models.trading import TradingSignal, SignalPerformance, db
from src.modules.kucoin_api.client import KuCoinClient

logger = logging.getLogger(__name__)

class PerformanceTracker:
    """Tracks signal performance using KuCoin price data"""
    
    def __init__(self):
        self.kucoin_client = KuCoinClient()
    
    def track_active_signals(self) -> Dict:
        """Track all active signals and update their status if needed"""
        try:
            # Get all active signals
            active_signals = TradingSignal.query.filter_by(status='ACTIVE').all()
            
            if not active_signals:
                logger.info("No active signals to track")
                return {'tracked': 0, 'updated': 0, 'errors': 0}
            
            # Group signals by pair to minimize API calls
            signals_by_pair = {}
            for signal in active_signals:
                pair = signal.pair
                if pair not in signals_by_pair:
                    signals_by_pair[pair] = []
                signals_by_pair[pair].append(signal)
            
            # Get current prices for all pairs
            kucoin_symbols = []
            for pair in signals_by_pair.keys():
                kucoin_symbol = self.kucoin_client.convert_hypurrscan_pair_to_kucoin(pair)
                kucoin_symbols.append(kucoin_symbol)
            
            current_prices = self.kucoin_client.get_multiple_prices(kucoin_symbols)
            
            tracked_count = 0
            updated_count = 0
            error_count = 0
            
            # Check each signal
            for pair, signals in signals_by_pair.items():
                kucoin_symbol = self.kucoin_client.convert_hypurrscan_pair_to_kucoin(pair)
                current_price = current_prices.get(kucoin_symbol)
                
                if current_price is None:
                    logger.warning(f"Could not get price for {kucoin_symbol}")
                    error_count += len(signals)
                    continue
                
                for signal in signals:
                    tracked_count += 1
                    
                    if self._check_and_update_signal(signal, current_price):
                        updated_count += 1
            
            logger.info(f"Tracked {tracked_count} signals, updated {updated_count}, errors {error_count}")
            
            return {
                'tracked': tracked_count,
                'updated': updated_count,
                'errors': error_count,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error tracking active signals: {str(e)}")
            return {'tracked': 0, 'updated': 0, 'errors': 1}
    
    def _check_and_update_signal(self, signal: TradingSignal, current_price: float) -> bool:
        """Check if a signal has hit SL or TP and update accordingly"""
        try:
            if not signal.entry_price:
                logger.warning(f"Signal {signal.id} has no entry price")
                return False
            
            # Check stop loss
            sl_hit = self.kucoin_client.check_stop_loss_hit(
                signal.entry_price, current_price, signal.stop_loss, signal.signal_type
            )
            
            if sl_hit:
                return self._update_signal_status(signal, 'SL_HIT', current_price)
            
            # Check take profits (in order)
            for i, tp_percentage in enumerate(signal.targets, 1):
                tp_hit = self.kucoin_client.check_take_profit_hit(
                    signal.entry_price, current_price, tp_percentage, signal.signal_type
                )
                
                if tp_hit:
                    new_status = f'TP{i}_HIT'
                    return self._update_signal_status(signal, new_status, current_price)
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking signal {signal.id}: {str(e)}")
            return False
    
    def _update_signal_status(self, signal: TradingSignal, new_status: str, hit_price: float) -> bool:
        """Update signal status and create performance record"""
        try:
            # Calculate PnL percentage
            pnl_percent = self.kucoin_client.calculate_price_change_percentage(
                signal.entry_price, hit_price
            )
            
            # For short positions, invert the PnL
            if signal.signal_type.upper() == 'SHORT':
                pnl_percent = -pnl_percent
            
            # Update signal status
            signal.status = new_status
            
            # Create performance record
            performance = SignalPerformance(
                signal_id=signal.id,
                outcome=new_status,
                hit_price=hit_price,
                hit_timestamp=datetime.utcnow(),
                pnl_percent=pnl_percent
            )
            
            db.session.add(performance)
            db.session.commit()
            
            logger.info(f"Updated signal {signal.id}: {signal.pair} {signal.signal_type} "
                       f"-> {new_status} at {hit_price} (PnL: {pnl_percent:.2f}%)")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error updating signal status: {str(e)}")
            return False
    
    def track_specific_signal(self, signal_id: int) -> Optional[Dict]:
        """Track a specific signal and return its current status"""
        try:
            signal = TradingSignal.query.get(signal_id)
            if not signal:
                return None
            
            if signal.status != 'ACTIVE':
                return {
                    'signal_id': signal_id,
                    'status': signal.status,
                    'message': 'Signal is not active'
                }
            
            # Get current price
            kucoin_symbol = self.kucoin_client.convert_hypurrscan_pair_to_kucoin(signal.pair)
            current_price = self.kucoin_client.get_price(kucoin_symbol)
            
            if current_price is None:
                return {
                    'signal_id': signal_id,
                    'status': signal.status,
                    'error': f'Could not get price for {kucoin_symbol}'
                }
            
            # Calculate current PnL
            if signal.entry_price:
                pnl_percent = self.kucoin_client.calculate_price_change_percentage(
                    signal.entry_price, current_price
                )
                if signal.signal_type.upper() == 'SHORT':
                    pnl_percent = -pnl_percent
            else:
                pnl_percent = 0
            
            # Check if status should be updated
            updated = self._check_and_update_signal(signal, current_price)
            
            return {
                'signal_id': signal_id,
                'pair': signal.pair,
                'signal_type': signal.signal_type,
                'entry_price': signal.entry_price,
                'current_price': current_price,
                'current_pnl_percent': pnl_percent,
                'status': signal.status,
                'updated': updated,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error tracking signal {signal_id}: {str(e)}")
            return None
    
    def get_performance_summary(self, days: int = 7) -> Dict:
        """Get performance summary for the last N days"""
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            # Get all performance records from the last N days
            performances = SignalPerformance.query.filter(
                SignalPerformance.hit_timestamp >= cutoff_date
            ).all()
            
            if not performances:
                return {
                    'days': days,
                    'total_signals': 0,
                    'summary': {}
                }
            
            # Calculate statistics
            total_signals = len(performances)
            profitable_signals = len([p for p in performances if p.pnl_percent > 0])
            
            total_pnl = sum(p.pnl_percent for p in performances)
            avg_pnl = total_pnl / total_signals if total_signals > 0 else 0
            
            # Group by outcome
            outcome_counts = {}
            outcome_pnl = {}
            
            for perf in performances:
                outcome = perf.outcome
                if outcome not in outcome_counts:
                    outcome_counts[outcome] = 0
                    outcome_pnl[outcome] = 0
                
                outcome_counts[outcome] += 1
                outcome_pnl[outcome] += perf.pnl_percent
            
            return {
                'days': days,
                'total_signals': total_signals,
                'profitable_signals': profitable_signals,
                'win_rate': (profitable_signals / total_signals * 100) if total_signals > 0 else 0,
                'total_pnl_percent': total_pnl,
                'average_pnl_percent': avg_pnl,
                'outcome_breakdown': {
                    'counts': outcome_counts,
                    'pnl': outcome_pnl
                },
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting performance summary: {str(e)}")
            return {}
    
    def backtest_signal(self, signal_id: int) -> Optional[Dict]:
        """Backtest a signal to see what would have happened"""
        try:
            signal = TradingSignal.query.get(signal_id)
            if not signal:
                return None
            
            # Get current price
            kucoin_symbol = self.kucoin_client.convert_hypurrscan_pair_to_kucoin(signal.pair)
            current_price = self.kucoin_client.get_price(kucoin_symbol)
            
            if not current_price or not signal.entry_price:
                return None
            
            # Calculate what would happen at current price
            pnl_percent = self.kucoin_client.calculate_price_change_percentage(
                signal.entry_price, current_price
            )
            
            if signal.signal_type.upper() == 'SHORT':
                pnl_percent = -pnl_percent
            
            # Check which levels would be hit
            sl_hit = self.kucoin_client.check_stop_loss_hit(
                signal.entry_price, current_price, signal.stop_loss, signal.signal_type
            )
            
            tp_hits = []
            for i, tp_percentage in enumerate(signal.targets, 1):
                tp_hit = self.kucoin_client.check_take_profit_hit(
                    signal.entry_price, current_price, tp_percentage, signal.signal_type
                )
                if tp_hit:
                    tp_hits.append(f'TP{i}')
            
            return {
                'signal_id': signal_id,
                'pair': signal.pair,
                'signal_type': signal.signal_type,
                'entry_price': signal.entry_price,
                'current_price': current_price,
                'pnl_percent': pnl_percent,
                'sl_hit': sl_hit,
                'tp_hits': tp_hits,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error backtesting signal {signal_id}: {str(e)}")
            return None

