"""
API routes for Telegram bot functionality
"""
from flask import Blueprint, request, jsonify
from src.modules.telegram_bot.manager import TelegramBotManager
import logging

logger = logging.getLogger(__name__)

telegram_bot_bp = Blueprint('telegram_bot', __name__)

def get_telegram_manager():
    """Get Telegram bot manager instance"""
    return TelegramBotManager()

@telegram_bot_bp.route('/config', methods=['GET'])
def get_config():
    """Get current Telegram bot configuration"""
    try:
        manager = get_telegram_manager()
        connection_status = manager.test_bot_connection()
        
        return jsonify({
            'success': True,
            'config': {
                'bot_configured': bool(manager.bot_token),
                'connection_status': connection_status
            }
        })
    except Exception as e:
        logger.error(f"Error getting Telegram config: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/config', methods=['PUT'])
def update_config():
    """Update Telegram bot configuration"""
    try:
        data = request.get_json()
        bot_token = data.get('bot_token')
        
        if not bot_token:
            return jsonify({
                'success': False,
                'error': 'bot_token is required'
            }), 400
        
        manager = get_telegram_manager()
        manager.set_bot_token(bot_token)
        
        # Test the new token
        connection_status = manager.test_bot_connection()
        
        return jsonify({
            'success': True,
            'message': 'Bot token updated successfully',
            'connection_status': connection_status
        })
        
    except Exception as e:
        logger.error(f"Error updating Telegram config: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/test-connection', methods=['POST'])
def test_connection():
    """Test Telegram bot connection"""
    try:
        manager = get_telegram_manager()
        result = manager.test_bot_connection()
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error testing connection: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/channels', methods=['GET'])
def get_channels():
    """Get all Telegram channels"""
    try:
        manager = get_telegram_manager()
        from src.models.trading import TelegramChannel
        
        channels = TelegramChannel.query.all()
        
        return jsonify({
            'success': True,
            'channels': [channel.to_dict() for channel in channels]
        })
        
    except Exception as e:
        logger.error(f"Error getting channels: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/channels', methods=['POST'])
def add_channel():
    """Add a new Telegram channel"""
    try:
        data = request.get_json()
        name = data.get('name')
        chat_id = data.get('chat_id')
        description = data.get('description', '')
        
        if not name or not chat_id:
            return jsonify({
                'success': False,
                'error': 'name and chat_id are required'
            }), 400
        
        manager = get_telegram_manager()
        success = manager.add_channel(name, chat_id, description)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Channel {name} added successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to add channel'
            }), 500
            
    except Exception as e:
        logger.error(f"Error adding channel: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/channels/<chat_id>', methods=['DELETE'])
def remove_channel(chat_id):
    """Remove a Telegram channel"""
    try:
        manager = get_telegram_manager()
        success = manager.remove_channel(chat_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Channel {chat_id} removed successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Channel not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error removing channel: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/channels/<chat_id>/toggle', methods=['PUT'])
def toggle_channel(chat_id):
    """Enable or disable a channel"""
    try:
        data = request.get_json()
        is_active = data.get('is_active')
        
        if is_active is None:
            return jsonify({
                'success': False,
                'error': 'is_active is required'
            }), 400
        
        manager = get_telegram_manager()
        success = manager.toggle_channel_status(chat_id, is_active)
        
        if success:
            status = "enabled" if is_active else "disabled"
            return jsonify({
                'success': True,
                'message': f'Channel {chat_id} {status} successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Channel not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error toggling channel: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/channels/<chat_id>/test', methods=['POST'])
def test_channel(chat_id):
    """Send a test message to a specific channel"""
    try:
        manager = get_telegram_manager()
        result = manager.test_channel(chat_id)
        
        return jsonify({
            'success': result['success'],
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error testing channel: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/broadcast/signal', methods=['POST'])
def broadcast_signal():
    """Broadcast a trading signal to all active channels"""
    try:
        data = request.get_json()
        signal_data = data.get('signal_data')
        
        if not signal_data:
            return jsonify({
                'success': False,
                'error': 'signal_data is required'
            }), 400
        
        manager = get_telegram_manager()
        result = manager.broadcast_signal(signal_data)
        
        return jsonify({
            'success': result['success'],
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error broadcasting signal: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/broadcast/performance', methods=['POST'])
def broadcast_performance():
    """Broadcast a performance update to all active channels"""
    try:
        data = request.get_json()
        signal_data = data.get('signal_data')
        outcome = data.get('outcome')
        hit_price = data.get('hit_price')
        pnl_percent = data.get('pnl_percent')
        
        if not all([signal_data, outcome, hit_price is not None, pnl_percent is not None]):
            return jsonify({
                'success': False,
                'error': 'signal_data, outcome, hit_price, and pnl_percent are required'
            }), 400
        
        manager = get_telegram_manager()
        result = manager.broadcast_performance_update(signal_data, outcome, hit_price, pnl_percent)
        
        return jsonify({
            'success': result['success'],
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error broadcasting performance: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/broadcast/summary', methods=['POST'])
def broadcast_summary():
    """Send daily performance summary to all active channels"""
    try:
        data = request.get_json()
        summary_data = data.get('summary_data')
        
        if not summary_data:
            return jsonify({
                'success': False,
                'error': 'summary_data is required'
            }), 400
        
        manager = get_telegram_manager()
        result = manager.send_daily_summary(summary_data)
        
        return jsonify({
            'success': result['success'],
            'result': result
        })
        
    except Exception as e:
        logger.error(f"Error broadcasting summary: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@telegram_bot_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get Telegram bot statistics"""
    try:
        manager = get_telegram_manager()
        stats = manager.get_channel_statistics()
        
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

