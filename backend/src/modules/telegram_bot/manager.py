"""
Telegram Bot Manager
Manages multiple Telegram channels and handles signal broadcasting
"""
import logging
from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from src.models.trading import TelegramChannel, db
from src.modules.telegram_bot.client import TelegramBotClient
from src.config.settings import telegram_config

logger = logging.getLogger(__name__)

class TelegramBotManager:
    """Manages Telegram bot operations and channel broadcasting"""
    
    def __init__(self):
        self.bot_token = telegram_config.bot_token
        self.client = TelegramBotClient(self.bot_token)
        self.initialize_default_channels()
    
    def set_bot_token(self, bot_token: str):
        """Set or update the bot token"""
        self.bot_token = bot_token
        self.client.set_bot_token(bot_token)
        logger.info("Bot token updated")
    
    def initialize_default_channels(self):
        """Initialize default Telegram channels if they don't exist"""
        try:
            # Check if we have any channels
            existing_channels = TelegramChannel.query.count()
            
            if existing_channels == 0:
                # Add default test channel (user should replace with actual channel)
                default_channel = TelegramChannel(
                    name="Test Channel",
                    chat_id="@your_channel_username",  # User should replace this
                    is_active=False,  # Disabled by default until configured
                    description="Default test channel - please configure with your actual channel"
                )
                
                db.session.add(default_channel)
                db.session.commit()
                logger.info("Default Telegram channel initialized")
                
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error initializing default channels: {str(e)}")
    
    def add_channel(self, name: str, chat_id: str, description: str = "") -> bool:
        """
        Add a new Telegram channel
        
        Args:
            name: Human-readable name for the channel
            chat_id: Telegram chat ID or username (@channel)
            description: Optional description
        
        Returns:
            bool: True if channel was added successfully
        """
        try:
            # Test if the channel is accessible
            if self.bot_token:
                chat_info = self.client.get_chat_info(chat_id)
                if not chat_info:
                    logger.warning(f"Could not access chat {chat_id} - adding anyway")
            
            channel = TelegramChannel(
                name=name,
                chat_id=chat_id,
                description=description,
                is_active=True
            )
            
            db.session.add(channel)
            db.session.commit()
            
            logger.info(f"Added Telegram channel: {name} ({chat_id})")
            return True
            
        except IntegrityError:
            db.session.rollback()
            logger.error(f"Channel with chat_id {chat_id} already exists")
            return False
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error adding channel: {str(e)}")
            return False
    
    def remove_channel(self, chat_id: str) -> bool:
        """Remove a Telegram channel"""
        try:
            channel = TelegramChannel.query.filter_by(chat_id=chat_id).first()
            if channel:
                db.session.delete(channel)
                db.session.commit()
                logger.info(f"Removed Telegram channel: {chat_id}")
                return True
            else:
                logger.warning(f"Channel {chat_id} not found")
                return False
                
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error removing channel: {str(e)}")
            return False
    
    def get_active_channels(self) -> List[TelegramChannel]:
        """Get all active Telegram channels"""
        try:
            return TelegramChannel.query.filter_by(is_active=True).all()
        except Exception as e:
            logger.error(f"Error getting active channels: {str(e)}")
            return []
    
    def toggle_channel_status(self, chat_id: str, is_active: bool) -> bool:
        """Enable or disable a channel"""
        try:
            channel = TelegramChannel.query.filter_by(chat_id=chat_id).first()
            if channel:
                channel.is_active = is_active
                db.session.commit()
                status = "enabled" if is_active else "disabled"
                logger.info(f"Channel {chat_id} {status}")
                return True
            else:
                logger.warning(f"Channel {chat_id} not found")
                return False
                
        except Exception as e:
            db.session.rollback()
            logger.error(f"Error toggling channel status: {str(e)}")
            return False
    
    def test_bot_connection(self) -> Dict:
        """Test the bot connection and return status"""
        if not self.bot_token:
            return {
                'connected': False,
                'error': 'Bot token not configured'
            }
        
        if self.client.test_connection():
            return {
                'connected': True,
                'bot_info': 'Connection successful'
            }
        else:
            return {
                'connected': False,
                'error': 'Failed to connect to Telegram Bot API'
            }
    
    def broadcast_signal(self, signal_data: Dict) -> Dict:
        """
        Broadcast a trading signal to all active channels
        
        Args:
            signal_data: Signal information dictionary
        
        Returns:
            dict: Broadcasting results
        """
        if not self.bot_token:
            logger.error("Bot token not configured")
            return {
                'success': False,
                'error': 'Bot token not configured',
                'sent_count': 0,
                'failed_count': 0
            }
        
        active_channels = self.get_active_channels()
        
        if not active_channels:
            logger.warning("No active channels configured")
            return {
                'success': False,
                'error': 'No active channels configured',
                'sent_count': 0,
                'failed_count': 0
            }
        
        sent_count = 0
        failed_count = 0
        failed_channels = []
        
        for channel in active_channels:
            try:
                success = self.client.send_signal(channel.chat_id, signal_data)
                if success:
                    sent_count += 1
                    # Update last message timestamp
                    channel.last_message_at = datetime.utcnow()
                    db.session.commit()
                else:
                    failed_count += 1
                    failed_channels.append(channel.name)
                    
            except Exception as e:
                failed_count += 1
                failed_channels.append(channel.name)
                logger.error(f"Error sending to channel {channel.name}: {str(e)}")
        
        logger.info(f"Signal broadcast: {sent_count} sent, {failed_count} failed")
        
        return {
            'success': sent_count > 0,
            'sent_count': sent_count,
            'failed_count': failed_count,
            'failed_channels': failed_channels,
            'total_channels': len(active_channels)
        }
    
    def broadcast_performance_update(self, signal_data: Dict, outcome: str, 
                                   hit_price: float, pnl_percent: float) -> Dict:
        """
        Broadcast a performance update to all active channels
        
        Args:
            signal_data: Original signal data
            outcome: Performance outcome ('SL_HIT', 'TP1_HIT', etc.)
            hit_price: Price at which the level was hit
            pnl_percent: Profit/Loss percentage
        
        Returns:
            dict: Broadcasting results
        """
        if not self.bot_token:
            return {
                'success': False,
                'error': 'Bot token not configured',
                'sent_count': 0,
                'failed_count': 0
            }
        
        active_channels = self.get_active_channels()
        sent_count = 0
        failed_count = 0
        
        for channel in active_channels:
            try:
                success = self.client.send_performance_update(
                    channel.chat_id, signal_data, outcome, hit_price, pnl_percent
                )
                if success:
                    sent_count += 1
                    channel.last_message_at = datetime.utcnow()
                    db.session.commit()
                else:
                    failed_count += 1
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Error sending performance update to {channel.name}: {str(e)}")
        
        return {
            'success': sent_count > 0,
            'sent_count': sent_count,
            'failed_count': failed_count,
            'total_channels': len(active_channels)
        }
    
    def send_daily_summary(self, summary_data: Dict) -> Dict:
        """Send daily performance summary to all active channels"""
        if not self.bot_token:
            return {
                'success': False,
                'error': 'Bot token not configured',
                'sent_count': 0,
                'failed_count': 0
            }
        
        active_channels = self.get_active_channels()
        sent_count = 0
        failed_count = 0
        
        for channel in active_channels:
            try:
                success = self.client.send_daily_summary(channel.chat_id, summary_data)
                if success:
                    sent_count += 1
                    channel.last_message_at = datetime.utcnow()
                    db.session.commit()
                else:
                    failed_count += 1
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Error sending daily summary to {channel.name}: {str(e)}")
        
        return {
            'success': sent_count > 0,
            'sent_count': sent_count,
            'failed_count': failed_count,
            'total_channels': len(active_channels)
        }
    
    def test_channel(self, chat_id: str) -> Dict:
        """Test sending a message to a specific channel"""
        if not self.bot_token:
            return {
                'success': False,
                'error': 'Bot token not configured'
            }
        
        test_message = f"🤖 Test message from Trading Signal Bot\\n\\n⏰ Time: {datetime.utcnow().strftime('%H:%M:%S UTC')}"
        
        success = self.client.send_message(chat_id, test_message, parse_mode='HTML')
        
        if success:
            return {
                'success': True,
                'message': 'Test message sent successfully'
            }
        else:
            return {
                'success': False,
                'error': 'Failed to send test message'
            }
    
    def get_channel_statistics(self) -> Dict:
        """Get statistics about configured channels"""
        try:
            total_channels = TelegramChannel.query.count()
            active_channels = TelegramChannel.query.filter_by(is_active=True).count()
            
            # Get channels with recent activity (last 24 hours)
            from datetime import timedelta
            recent_cutoff = datetime.utcnow() - timedelta(hours=24)
            recent_active = TelegramChannel.query.filter(
                TelegramChannel.last_message_at >= recent_cutoff
            ).count()
            
            return {
                'total_channels': total_channels,
                'active_channels': active_channels,
                'inactive_channels': total_channels - active_channels,
                'recent_activity': recent_active,
                'bot_configured': bool(self.bot_token)
            }
            
        except Exception as e:
            logger.error(f"Error getting channel statistics: {str(e)}")
            return {}

