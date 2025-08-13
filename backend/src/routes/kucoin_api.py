"""
API routes for KuCoin integration and performance tracking
"""
from flask import Blueprint, request, jsonify
from src.modules.kucoin_api.client import KuCoinClient
from src.modules.kucoin_api.performance_tracker import PerformanceTracker
import logging

logger = logging.getLogger(__name__)

kucoin_api_bp = Blueprint('kucoin_api', __name__)

def get_kucoin_client():
    """Get KuCoin client instance"""
    return KuCoinClient()

def get_performance_tracker():
    """Get performance tracker instance"""
    return PerformanceTracker()

@kucoin_api_bp.route('/price/<symbol>', methods=['GET'])
def get_price(symbol):
    """Get current price for a symbol"""
    try:
        client = get_kucoin_client()
        price = client.get_price(symbol)
        
        if price is not None:
            return jsonify({
                'success': True,
                'symbol': symbol,
                'price': price
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Could not get price for {symbol}'
            }), 404
            
    except Exception as e:
        logger.error(f"Error getting price for {symbol}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/prices', methods=['POST'])
def get_multiple_prices():
    """Get current prices for multiple symbols"""
    try:
        data = request.get_json()
        symbols = data.get('symbols', [])
        
        if not symbols:
            return jsonify({
                'success': False,
                'error': 'symbols list is required'
            }), 400
        
        client = get_kucoin_client()
        prices = client.get_multiple_prices(symbols)
        
        return jsonify({
            'success': True,
            'prices': prices,
            'symbols_requested': len(symbols),
            'symbols_found': len(prices)
        })
        
    except Exception as e:
        logger.error(f"Error getting multiple prices: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/ticker/<symbol>', methods=['GET'])
def get_ticker(symbol):
    """Get full ticker data for a symbol"""
    try:
        client = get_kucoin_client()
        ticker = client.get_ticker(symbol)
        
        if ticker:
            return jsonify({
                'success': True,
                'ticker': ticker
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Could not get ticker for {symbol}'
            }), 404
            
    except Exception as e:
        logger.error(f"Error getting ticker for {symbol}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/symbols', methods=['GET'])
def get_symbols():
    """Get list of all available trading symbols"""
    try:
        client = get_kucoin_client()
        symbols = client.get_symbols_list()
        
        return jsonify({
            'success': True,
            'symbols': symbols,
            'count': len(symbols)
        })
        
    except Exception as e:
        logger.error(f"Error getting symbols list: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/convert-symbol', methods=['POST'])
def convert_symbol():
    """Convert Hypurrscan pair format to KuCoin format"""
    try:
        data = request.get_json()
        pair = data.get('pair')
        
        if not pair:
            return jsonify({
                'success': False,
                'error': 'pair is required'
            }), 400
        
        client = get_kucoin_client()
        kucoin_symbol = client.convert_hypurrscan_pair_to_kucoin(pair)
        
        # Check if the symbol exists
        exists = client.check_symbol_exists(kucoin_symbol)
        
        return jsonify({
            'success': True,
            'original_pair': pair,
            'kucoin_symbol': kucoin_symbol,
            'exists': exists
        })
        
    except Exception as e:
        logger.error(f"Error converting symbol: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/performance/track-all', methods=['POST'])
def track_all_signals():
    """Track all active signals and update their status"""
    try:
        tracker = get_performance_tracker()
        result = tracker.track_active_signals()
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error tracking all signals: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/performance/track/<int:signal_id>', methods=['GET'])
def track_signal(signal_id):
    """Track a specific signal"""
    try:
        tracker = get_performance_tracker()
        result = tracker.track_specific_signal(signal_id)
        
        if result:
            return jsonify({
                'success': True,
                'result': result
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Signal not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error tracking signal {signal_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/performance/summary', methods=['GET'])
def get_performance_summary():
    """Get performance summary"""
    try:
        days = request.args.get('days', 7, type=int)
        tracker = get_performance_tracker()
        summary = tracker.get_performance_summary(days)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting performance summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/performance/backtest/<int:signal_id>', methods=['GET'])
def backtest_signal(signal_id):
    """Backtest a signal"""
    try:
        tracker = get_performance_tracker()
        result = tracker.backtest_signal(signal_id)
        
        if result:
            return jsonify({
                'success': True,
                'backtest': result
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Signal not found or could not backtest'
            }), 404
            
    except Exception as e:
        logger.error(f"Error backtesting signal {signal_id}: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@kucoin_api_bp.route('/market-summary', methods=['GET'])
def get_market_summary():
    """Get market data summary"""
    try:
        symbols_param = request.args.get('symbols')
        symbols = symbols_param.split(',') if symbols_param else None
        
        client = get_kucoin_client()
        summary = client.get_market_data_summary(symbols)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting market summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

