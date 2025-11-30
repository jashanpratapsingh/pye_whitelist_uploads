"""
Whitelist management for Telegram bot.
Handles user authorization checks.
"""
from config import Config


class WhitelistManager:
    """Manages whitelist of authorized users."""
    
    def __init__(self):
        self.whitelisted_users = set(Config.WHITELISTED_USERS)
    
    def is_whitelisted(self, username: str) -> bool:
        """
        Check if a username is whitelisted.
        
        Args:
            username: Telegram username (with or without @)
            
        Returns:
            True if user is whitelisted, False otherwise
        """
        # Remove @ if present
        username = username.lstrip("@").lower()
        return username in {u.lower() for u in self.whitelisted_users}
    
    def add_user(self, username: str) -> bool:
        """
        Add a user to the whitelist.
        
        Args:
            username: Telegram username to add
            
        Returns:
            True if added successfully, False if already exists
        """
        username = username.lstrip("@").lower()
        if username in {u.lower() for u in self.whitelisted_users}:
            return False
        
        self.whitelisted_users.add(username)
        return True
    
    def remove_user(self, username: str) -> bool:
        """
        Remove a user from the whitelist.
        
        Args:
            username: Telegram username to remove
            
        Returns:
            True if removed successfully, False if not found
        """
        username = username.lstrip("@").lower()
        if username not in {u.lower() for u in self.whitelisted_users}:
            return False
        
        self.whitelisted_users.discard(username)
        return True


# Global whitelist manager instance
whitelist_manager = WhitelistManager()

