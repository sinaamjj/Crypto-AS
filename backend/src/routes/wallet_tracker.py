"""
API routes for wallet tracking functionality
"""
from flask import Blueprint, request, jsonify
from src.modules.wallet_tracker.tracker import WalletTracker
import logging

logger = logging.getLogger(__name__)

wallet_tracker_bp = Blueprint('wallet_tracker', __name__)

def get_tracker():
    """Get tracker instance and ensure default wallets are initialized"""
    tracker = WalletTracker()
    tracker.initialize_default_wallets()
    return tracker

@wallet_tracker_bp.route('/wallets', methods=['GET'])
def get_wallets():
    """Get all active tracked wallets"""
    try:
        tracker = get_tracker()
        wallets = tracker.get_active_wallets()
        return jsonify({
            'success': True,
            'wallets': [wallet.to_dict() for wallet in wallets]
        })
    except Exception as e:
        logger.error(f"Error getting wallets: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/wallets', methods=['POST'])
def add_wallet():
    """Add a new wallet to track"""
    try:
        data = request.get_json()
        wallet_address = data.get('wallet_address')
        
        if not wallet_address:
            return jsonify({
                'success': False,
                'error': 'wallet_address is required'
            }), 400
        
        tracker = get_tracker()
        success = tracker.add_wallet(wallet_address)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Wallet {wallet_address} added successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to add wallet'
            }), 500
            
    except Exception as e:
        logger.error(f"Error adding wallet: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/wallets/<wallet_address>', methods=['DELETE'])
def remove_wallet(wallet_address):
    """Remove a wallet from tracking"""
    try:
        tracker = get_tracker()
        success = tracker.remove_wallet(wallet_address)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Wallet {wallet_address} removed successfully'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Wallet not found'
            }), 404
            
    except Exception as e:
        logger.error(f"Error removing wallet: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/wallets/<wallet_address>/positions', methods=['GET'])
def get_wallet_positions(wallet_address):
    """Get current positions for a specific wallet"""
    try:
        tracker = get_tracker()
        positions = tracker.track_wallet_positions(wallet_address)
        return jsonify({
            'success': True,
            'wallet_address': wallet_address,
            'positions': [pos.to_dict() if hasattr(pos, 'to_dict') else pos for pos in positions]
        })
    except Exception as e:
        logger.error(f"Error getting wallet positions: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/track-all', methods=['POST'])
def track_all_wallets():
    """Track positions for all active wallets"""
    try:
        tracker = get_tracker()
        results = tracker.track_all_wallets()
        
        total_positions = sum(len(positions) for positions in results.values())
        
        return jsonify({
            'success': True,
            'message': f'Tracked {len(results)} wallets, found {total_positions} new positions',
            'results': results
        })
    except Exception as e:
        logger.error(f"Error tracking all wallets: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/positions/recent', methods=['GET'])
def get_recent_positions():
    """Get recent positions across all wallets"""
    try:
        minutes = request.args.get('minutes', 10, type=int)
        tracker = get_tracker()
        positions = tracker.get_recent_positions(minutes)
        
        return jsonify({
            'success': True,
            'minutes': minutes,
            'positions': [pos.to_dict() for pos in positions]
        })
    except Exception as e:
        logger.error(f"Error getting recent positions: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@wallet_tracker_bp.route('/statistics', methods=['GET'])
def get_statistics():
    """Get wallet tracking statistics"""
    try:
        tracker = get_tracker()
        stats = tracker.get_wallet_statistics()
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

