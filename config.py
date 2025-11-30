"""
Configuration management for the Telegram bot.
Loads environment variables and provides configuration access.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for the Telegram bot."""
    
    # Telegram Bot Configuration
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    BD_CHANNEL_ID = os.getenv("BD_CHANNEL_ID")
    
    # Supabase Configuration
    SUPABASE_URL = os.getenv("SUPABASE_URL")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY")
    
    # AWS S3 Configuration
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
    
    # Whitelist Configuration
    WHITELISTED_USERS = [
        username.strip() 
        for username in os.getenv("WHITELISTED_USERS", "").split(",") 
        if username.strip()
    ]
    
    # Validator Configuration
    DEFAULT_PT_IMAGE_URL = os.getenv("DEFAULT_PT_IMAGE_URL", "https://assets.pye.fi/ysol_psol_logos/sol_psol.png")
    DEFAULT_YT_IMAGE_URL = os.getenv("DEFAULT_YT_IMAGE_URL", "https://assets.pye.fi/ysol_psol_logos/sol_ysol.png")
    VALIDATOR_S3_FOLDER = "ysol_psol_logo"
    
    @classmethod
    def validate(cls):
        """Validate that all required configuration is present."""
        required_vars = [
            ("TELEGRAM_BOT_TOKEN", cls.TELEGRAM_BOT_TOKEN),
            ("BD_CHANNEL_ID", cls.BD_CHANNEL_ID),
            ("SUPABASE_URL", cls.SUPABASE_URL),
            ("SUPABASE_KEY", cls.SUPABASE_KEY),
            ("AWS_ACCESS_KEY_ID", cls.AWS_ACCESS_KEY_ID),
            ("AWS_SECRET_ACCESS_KEY", cls.AWS_SECRET_ACCESS_KEY),
            ("S3_BUCKET_NAME", cls.S3_BUCKET_NAME),
        ]
        
        missing = [var_name for var_name, var_value in required_vars if not var_value]
        
        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}"
            )
        
        return True

