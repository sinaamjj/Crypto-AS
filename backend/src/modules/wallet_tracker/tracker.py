"""
Wallet Activity Tracker Module
Monitors wallet activities and stores position data in the database
"""
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from sqlalchemy.exc import IntegrityError

from src.models.trading import WalletPosition, TrackedWallet, db
from src.modules.wallet_tracker.hypurrscan_client import HypurrscanClient, WebScrapingClient
from src.config.settings import DEFAULT_WALLETS

logger = logging.getLogger(__name__)

class WalletTracker:
    """Main wallet tracking service"""
    
    def __init__(self):
        self.hypurrscan_client = HypurrscanClient()
        self.scraping_client = WebScrapingClient()
        # Don't initialize wallets during import - do it when needed
    
    def initialize_default_wallets(self):
        """Initialize the database with default wallet addresses"""
        try:
            for wallet_address in DEFAULT_WALLETS:
                existing_wallet = TrackedWallet.query.filter_by(
                    wallet_address=wallet_address
                ).first()
                
                if not existing_wallet:
                    new_wallet = TrackedWallet(
                        wallet_address=wallet_address,
                        is_active=True
                    )
                    db.session.add(new_wallet)
            
            db.session.commit()
            logger.info(f"Initialized {len(DEFAULT_WALLETS)} default wallets")
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error initializing default wallets: {str(e)}")
    
    def add_wallet(self, wallet_address: str) -> bool:
        """Add a new wallet to track"""
        try:
            existing_wallet = TrackedWallet.query.filter_by(
                wallet_address=wallet_address
            ).first()
            
            if existing_wallet:
                if not existing_wallet.is_active:
                    existing_wallet.is_active = True
                    db.session.commit()
                    logger.info(f"Reactivated wallet: {wallet_address}")
                return True
            
            new_wallet = TrackedWallet(
                wallet_address=wallet_address,
                is_active=True
            )
            db.session.add(new_wallet)
            db.session.commit()
            
            logger.info(f"Added new wallet: {wallet_address}")
            return True
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error adding wallet {wallet_address}: {str(e)}")
            return False
    
    def remove_wallet(self, wallet_address: str) -> bool:
        """Remove a wallet from tracking (mark as inactive)"""
        try:
            wallet = TrackedWallet.query.filter_by(
                wallet_address=wallet_address
            ).first()
            
            if wallet:
                wallet.is_active = False
                db.session.commit()
                logger.info(f"Deactivated wallet: {wallet_address}")
                return True
            else:
                logger.warning(f"Wallet not found: {wallet_address}")
                return False
                
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error removing wallet {wallet_address}: {str(e)}")
            return False
    
    def get_active_wallets(self) -> List[TrackedWallet]:
        """Get all active tracked wallets"""
        try:
            return TrackedWallet.query.filter_by(is_active=True).all()
        except Exception as e:
            logger.error(f"Error fetching active wallets: {str(e)}")
            return []
    
    def track_wallet_positions(self, wallet_address: str) -> List[Dict]:
        """Track current positions for a specific wallet"""
        try:
            # Try API first, fallback to scraping
            positions = self.hypurrscan_client.get_wallet_perp_positions(wallet_address)
            
            if not positions:
                # Fallback to web scraping
                positions = self.scraping_client.get_wallet_perp_positions(wallet_address)
            
            # Store positions in database
            stored_positions = []
            for position in positions:
                if self._is_new_position(wallet_address, position):
                    stored_position = self._store_position(wallet_address, position)
                    if stored_position:
                        stored_positions.append(stored_position)
            
            # Update last checked timestamp
            self._update_wallet_last_checked(wallet_address)
            
            return stored_positions
            
        except Exception as e:
            logger.error(f"Error tracking positions for {wallet_address}: {str(e)}")
            return []
    
    def _is_new_position(self, wallet_address: str, position: Dict) -> bool:
        """Check if this is a new position (not already stored)"""
        try:
            # Check if we have a recent position for this wallet/pair combination
            recent_time = datetime.utcnow() - timedelta(minutes=5)
            
            existing_position = WalletPosition.query.filter_by(
                wallet_address=wallet_address,
                pair=position.get('pair'),
                position_type=position.get('side')
            ).filter(
                WalletPosition.entry_timestamp >= recent_time
            ).first()
            
            return existing_position is None
            
        except Exception as e:
            logger.error(f"Error checking if position is new: {str(e)}")
            return True  # Default to treating as new
    
    def _store_position(self, wallet_address: str, position: Dict) -> Optional[WalletPosition]:
        """Store a position in the database"""
        try:
            wallet_position = WalletPosition(
                wallet_address=wallet_address,
                pair=position.get('pair'),
                position_type=position.get('side'),
                entry_timestamp=position.get('timestamp', datetime.utcnow()),
                trade_size=position.get('amount'),
                entry_price=position.get('entry_price')
            )
            
            db.session.add(wallet_position)
            db.session.commit()
            
            logger.info(f"Stored position: {wallet_address} - {position.get('pair')} {position.get('side')}")
            return wallet_position
            
        except IntegrityError:
            db.session.rollback()
            logger.warning(f"Position already exists: {wallet_address} - {position.get('pair')}")
            return None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error storing position: {str(e)}")
            return None
    
    def _update_wallet_last_checked(self, wallet_address: str):
        """Update the last checked timestamp for a wallet"""
        try:
            wallet = TrackedWallet.query.filter_by(
                wallet_address=wallet_address
            ).first()
            
            if wallet:
                wallet.last_checked = datetime.utcnow()
                db.session.commit()
                
        except Exception as e:
            logger.error(f"Error updating last checked for {wallet_address}: {str(e)}")
    
    def track_all_wallets(self) -> Dict[str, List[Dict]]:
        """Track positions for all active wallets"""
        results = {}
        active_wallets = self.get_active_wallets()
        
        logger.info(f"Tracking {len(active_wallets)} active wallets")
        
        for wallet in active_wallets:
            positions = self.track_wallet_positions(wallet.wallet_address)
            results[wallet.wallet_address] = positions
        
        return results
    
    def get_recent_positions(self, minutes: int = 10) -> List[WalletPosition]:
        """Get positions opened in the last N minutes"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
            
            return WalletPosition.query.filter(
                WalletPosition.entry_timestamp >= cutoff_time
            ).order_by(WalletPosition.entry_timestamp.desc()).all()
            
        except Exception as e:
            logger.error(f"Error fetching recent positions: {str(e)}")
            return []
    
    def get_wallet_statistics(self) -> Dict:
        """Get statistics about tracked wallets and positions"""
        try:
            total_wallets = TrackedWallet.query.count()
            active_wallets = TrackedWallet.query.filter_by(is_active=True).count()
            total_positions = WalletPosition.query.count()
            
            recent_positions = len(self.get_recent_positions(60))  # Last hour
            
            return {
                'total_wallets': total_wallets,
                'active_wallets': active_wallets,
                'total_positions': total_positions,
                'recent_positions_1h': recent_positions
            }
            
        except Exception as e:
            logger.error(f"Error getting wallet statistics: {str(e)}")
            return {}

