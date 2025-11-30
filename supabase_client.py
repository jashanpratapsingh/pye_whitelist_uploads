"""
Supabase client for database operations.
Handles all interactions with Supabase database.
"""
from supabase import create_client, Client
from config import Config
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class SupabaseClient:
    """Client for interacting with Supabase database."""
    
    def __init__(self):
        """Initialize Supabase client."""
        # Validate credentials before creating client
        if not Config.SUPABASE_URL:
            raise ValueError("SUPABASE_URL is not set in .env file")
        if not Config.SUPABASE_KEY:
            raise ValueError("SUPABASE_KEY is not set in .env file")
        
        # Check if using wrong key type
        if Config.SUPABASE_KEY.startswith("sb_secret_"):
            raise ValueError(
                "You're using a SECRET key, but the bot needs the ANON/PUBLIC key.\n"
                "Go to Supabase Dashboard → Settings → API → Copy the 'anon' 'public' key\n"
                "The anon key starts with 'eyJ' (JWT token format)"
            )
        
        if not Config.SUPABASE_KEY.startswith("eyJ"):
            logger.warning(
                "SUPABASE_KEY doesn't look like a standard anon key (should start with 'eyJ'). "
                "Make sure you're using the 'anon' 'public' key from Settings → API"
            )
        
        try:
            self.client: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
            logger.info("Successfully connected to Supabase")
        except Exception as e:
            error_msg = str(e)
            if "Invalid API key" in error_msg:
                raise ValueError(
                "Invalid API key. Please check:\n"
                "1. Go to Supabase Dashboard → Settings → API\n"
                "2. Copy the 'anon' 'public' key (not the 'service_role' key)\n"
                "3. The key should start with 'eyJ' (JWT token format)\n"
                "4. Make sure there are no extra spaces or quotes in your .env file"
            )
            raise
    
    def update_stake_entry(
        self,
        stake_id: Optional[str] = None,
        name: Optional[str] = None,
        symbol: Optional[str] = None,
        logo_url: Optional[str] = None,
        image_urls: Optional[List[str]] = None,
        vote_info: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Update or create a stake entry in Supabase.
        
        Args:
            stake_id: ID of existing stake (for updates)
            name: Name of the stake
            symbol: Symbol/ticker of the stake
            logo_url: URL of the logo image
            image_urls: List of image URLs
            vote_info: Dictionary containing vote information
            **kwargs: Additional fields to update
            
        Returns:
            Dictionary with success status and data/error message
        """
        try:
            # Validate symbol length (common constraint)
            if symbol and len(symbol) > 10:
                return {
                    "success": False,
                    "error": f"Symbol '{symbol}' is too long. Maximum length is 10 characters."
                }
            
            # Prepare update data
            update_data: Dict[str, Any] = {}
            
            if name:
                update_data["name"] = name
            if symbol:
                update_data["symbol"] = symbol
            if logo_url:
                update_data["logo_url"] = logo_url
            if image_urls:
                update_data["image_urls"] = image_urls
            if vote_info:
                update_data["vote_info"] = vote_info
            
            # Add any additional kwargs
            update_data.update(kwargs)
            
            if not update_data:
                return {
                    "success": False,
                    "error": "No data provided to update."
                }
            
            # If stake_id provided, update existing entry
            if stake_id:
                response = self.client.table("stakes").update(update_data).eq("id", stake_id).execute()
                if response.data:
                    return {
                        "success": True,
                        "data": response.data[0],
                        "message": f"Successfully updated stake entry with ID: {stake_id}"
                    }
                else:
                    return {
                        "success": False,
                        "error": f"No stake found with ID: {stake_id}"
                    }
            else:
                # Create new entry
                response = self.client.table("stakes").insert(update_data).execute()
                if response.data:
                    return {
                        "success": True,
                        "data": response.data[0],
                        "message": "Successfully created new stake entry"
                    }
                else:
                    return {
                        "success": False,
                        "error": "Failed to create stake entry. No data returned."
                    }
        
        except Exception as e:
            logger.error(f"Supabase error: {str(e)}")
            error_message = str(e)
            
            # Extract more user-friendly error messages
            if "duplicate key" in error_message.lower():
                return {
                    "success": False,
                    "error": "A stake with this symbol already exists."
                }
            elif "violates" in error_message.lower():
                return {
                    "success": False,
                    "error": f"Data validation error: {error_message}"
                }
            else:
                return {
                    "success": False,
                    "error": f"Database error: {error_message}"
                }
    
    def get_stake_by_symbol(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get a stake entry by symbol.
        
        Args:
            symbol: Symbol to search for
            
        Returns:
            Stake data if found, None otherwise
        """
        try:
            response = self.client.table("stakes").select("*").eq("symbol", symbol).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error fetching stake by symbol: {str(e)}")
            return None
    
    def list_stakes(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        List recent stake entries.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of stake entries
        """
        try:
            response = self.client.table("stakes").select("*").limit(limit).order("created_at", desc=True).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error listing stakes: {str(e)}")
            return []
    
    def get_validator_by_vote_pubkey(self, vote_pubkey: str) -> Optional[Dict[str, Any]]:
        """
        Get a validator entry by vote_pubkey.
        
        Args:
            vote_pubkey: Vote public key to search for
            
        Returns:
            Validator data if found, None otherwise
        """
        try:
            response = self.client.table("validator_metadata_configs").select("*").eq("vote_pubkey", vote_pubkey).execute()
            if response.data:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Error fetching validator by vote_pubkey: {str(e)}")
            return None
    
    def create_validator_entry(
        self,
        vote_pubkey: str,
        name: str,
        symbol: str,
        pt_image_url: str,
        yt_image_url: str,
        organization_id: Optional[int] = None,
        node_stack: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new validator entry in validator_metadata_configs table.
        
        Args:
            vote_pubkey: Vote public key (primary key, required)
            name: Validator name (required)
            symbol: Validator symbol (required)
            pt_image_url: PT image URL (required)
            yt_image_url: YT image URL (required)
            organization_id: Organization ID (optional)
            node_stack: Node stack as JSONB (optional)
            
        Returns:
            Dictionary with success status and data/error message
        """
        try:
            # Prepare insert data
            insert_data: Dict[str, Any] = {
                "vote_pubkey": vote_pubkey,
                "name": name,
                "symbol": symbol,
                "pt_image_url": pt_image_url,
                "yt_image_url": yt_image_url
            }
            
            if organization_id is not None:
                insert_data["organization_id"] = organization_id
            
            if node_stack is not None:
                insert_data["node_stack"] = node_stack
            
            # Insert new entry
            response = self.client.table("validator_metadata_configs").insert(insert_data).execute()
            
            if response.data:
                return {
                    "success": True,
                    "data": response.data[0],
                    "message": f"Successfully created validator entry for {name}"
                }
            else:
                return {
                    "success": False,
                    "error": "Failed to create validator entry. No data returned."
                }
        
        except Exception as e:
            logger.error(f"Supabase error creating validator: {str(e)}")
            error_message = str(e)
            
            # Extract more user-friendly error messages
            if "duplicate key" in error_message.lower() or "unique constraint" in error_message.lower():
                return {
                    "success": False,
                    "error": f"A validator with vote_pubkey '{vote_pubkey}' already exists."
                }
            elif "violates" in error_message.lower():
                return {
                    "success": False,
                    "error": f"Data validation error: {error_message}"
                }
            else:
                return {
                    "success": False,
                    "error": f"Database error: {error_message}"
                }


# Global Supabase client instance
supabase_client = SupabaseClient()

