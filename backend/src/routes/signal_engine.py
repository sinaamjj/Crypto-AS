"""
API routes for signal detection functionality
"""
from flask import Blueprint, request, jsonify
from src.modules.signal_engine.detector import SignalDetector
import logging

logger = logging.getLogger(__name__)

signal_engine_bp = Blueprint('signal_engine', __name__)

def get_detector():
    """Get signal detector instance"""
    return SignalDetector()

@signal_engine_bp.route('/detect', methods=['POST'])
def detect_signals():
    """Manually trigger signal detection"""
    try:
        detector = get_detector()
        signals = detector.process_and_store_signals()
        
        return jsonify({
            'success': True,
            'message': f'Detected and stored {len(signals)} new signals',
            'signals': [signal.to_dict() for signal in signals]
        })
    except Exception as e:
        logger.error(f"Error detecting signals: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/signals/active', methods=['GET'])
def get_active_signals():
    """Get all active trading signals"""
    try:
        detector = get_detector()
        signals = detector.get_active_signals()
        
        return jsonify({
            'success': True,
            'signals': [signal.to_dict() for signal in signals]
        })
    except Exception as e:
        logger.error(f"Error getting active signals: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/signals/recent', methods=['GET'])
def get_recent_signals():
    """Get recent trading signals"""
    try:
        hours = request.args.get('hours', 24, type=int)
        detector = get_detector()
        signals = detector.get_recent_signals(hours)
        
        return jsonify({
            'success': True,
            'hours': hours,
            'signals': [signal.to_dict() for signal in signals]
        })
    except Exception as e:
        logger.error(f"Error getting recent signals: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/signals/<int:signal_id>/status', methods=['PUT'])
def update_signal_status(signal_id):
    """Update the status of a trading signal"""
    try:
        data = request.get_json()
        new_status = data.get('status')
        
        if not new_status:
            return jsonify({
                'success': False,
                'error': 'status is required'
            }), 400
        
        valid_statuses = ['ACTIVE', 'TP1_HIT', 'TP2_HIT', 'TP3_HIT', 'SL_HIT']
        if new_status not in valid_statuses:
            return jsonify({
                'success': False,
                'error': f'Invalid status. Must be one of: {valid_statuses}'
            }), 400
        
        detector = get_detector()
        success = detector.update_signal_status(signal_id, new_status)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Signal {signal_id} status updated to {new_status}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Signal not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error updating signal status: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/config', methods=['GET'])
def get_config():
    """Get current signal detection configuration"""
    try:
        detector = get_detector()
        config = {
            'wallet_count_threshold': detector.wallet_count_threshold,
            'time_window_minutes': detector.time_window_minutes,
            'default_sl_percent': detector.default_sl_percent,
            'target_percentages': detector.target_percentages
        }
        
        return jsonify({
            'success': True,
            'config': config
        })
    except Exception as e:
        logger.error(f"Error getting config: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/config', methods=['PUT'])
def update_config():
    """Update signal detection configuration"""
    try:
        data = request.get_json()
        
        detector = get_detector()
        detector.update_config(
            wallet_count=data.get('wallet_count'),
            time_window=data.get('time_window'),
            sl_percent=data.get('sl_percent'),
            tp_percentages=data.get('tp_percentages')
        )
        
        return jsonify({
            'success': True,
            'message': 'Configuration updated successfully',
            'config': {
                'wallet_count_threshold': detector.wallet_count_threshold,
                'time_window_minutes': detector.time_window_minutes,
                'default_sl_percent': detector.default_sl_percent,
                'target_percentages': detector.target_percentages
            }
        })
    except Exception as e:
        logger.error(f"Error updating config: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@signal_engine_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get signal detection statistics"""
    try:
        detector = get_detector()
        stats = detector.get_signal_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

