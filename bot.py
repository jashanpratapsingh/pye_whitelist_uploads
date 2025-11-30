"""
Main Telegram bot implementation.
Handles all bot commands and interactions.
"""
import logging
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)
from config import Config
from whitelist import whitelist_manager
from supabase_client import supabase_client
from s3_handler import s3_handler
from typing import Dict, Any, List
import re

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# Store temporary data for multi-step commands
user_sessions: Dict[int, Dict[str, Any]] = {}


def normalize_validator_name(name: str) -> str:
    """
    Normalize validator name: lowercase, replace spaces with underscores.
    
    Args:
        name: Validator name
        
    Returns:
        Normalized name (e.g., "Kairos research" -> "kairos_research")
    """
    return name.lower().replace(" ", "_")


def is_from_bd_channel(update: Update) -> bool:
    """Check if the message is from the authorized BD channel/group."""
    try:
        chat_id = update.effective_chat.id
        bd_channel_id_str = str(Config.BD_CHANNEL_ID).strip()
        
        if not bd_channel_id_str:
            logger.error("BD_CHANNEL_ID is not set in .env file")
            return False
        
        # Try to convert both to int for comparison
        try:
            bd_channel_id = int(bd_channel_id_str)
            is_match = chat_id == bd_channel_id
            if not is_match:
                logger.debug(
                    f"Channel ID mismatch - Chat ID: {chat_id} (type: {type(chat_id).__name__}), "
                    f"Expected: {bd_channel_id} (type: {type(bd_channel_id).__name__})"
                )
            return is_match
        except ValueError:
            # If conversion fails, try string comparison
            logger.warning(f"BD_CHANNEL_ID is not a number: {bd_channel_id_str}, trying string comparison")
            return str(chat_id) == bd_channel_id_str
    except (TypeError, AttributeError) as e:
        logger.error(f"Error checking BD channel: {e}, BD_CHANNEL_ID: {Config.BD_CHANNEL_ID}")
        return False


def is_authorized(update: Update) -> bool:
    """Check if user is authorized to use the bot."""
    # First check if message is from BD channel
    if not is_from_bd_channel(update):
        logger.warning(
            f"Authorization failed - not from BD channel. "
            f"Chat ID: {update.effective_chat.id}, Expected: {Config.BD_CHANNEL_ID}"
        )
        return False
    
    # Then check if user is whitelisted
    user = update.effective_user
    if not user or not user.username:
        logger.warning(
            f"Authorization failed - user has no username. "
            f"User ID: {user.id if user else 'N/A'}"
        )
        return False
    
    is_whitelisted = whitelist_manager.is_whitelisted(user.username)
    if not is_whitelisted:
        logger.warning(
            f"Authorization failed - user not whitelisted. "
            f"Username: {user.username}, Whitelist: {Config.WHITELISTED_USERS}"
        )
    return is_whitelisted


async def send_error_message(update: Update, context: ContextTypes.DEFAULT_TYPE, error: str):
    """Send error message to user."""
    await update.message.reply_text(
        f"❌ Error: {error}\n\nPlease try again or contact support.",
        parse_mode='Markdown'
    )


async def reject_non_bd_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reject messages that are not from the BD channel."""
    # Silently ignore - don't respond to messages outside BD channel
    # This prevents the bot from responding in DMs or other groups
    logger.info(f"Message rejected - not from BD channel. Chat ID: {update.effective_chat.id}")
    pass


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        user = update.effective_user
        error_msg = "🚫 You are not authorized to use this bot.\n\n"
        
        if not user or not user.username:
            error_msg += "❌ **Issue**: You don't have a Telegram username set.\n"
            error_msg += "Please set a username in Telegram Settings → Username, then try again."
        else:
            error_msg += f"❌ **Issue**: Username `{user.username}` is not in the whitelist.\n\n"
            error_msg += "**Possible solutions:**\n"
            error_msg += "1. Contact an administrator to add your username to the whitelist\n"
            error_msg += f"2. Your username should be added to `.env` as: `WHITELISTED_USERS={user.username},...`\n"
            error_msg += f"3. Current chat ID: `{update.effective_chat.id}` (Expected: `{Config.BD_CHANNEL_ID}`)"
        
        await update.message.reply_text(error_msg, parse_mode='Markdown')
        return
    
    welcome_message = (
        "👋 Welcome to Pi Finance BD Bot!\n\n"
        "This bot helps you whitelist validators and update Supabase entries directly from Telegram.\n\n"
        "📋 Available commands:\n"
        "/whitelist_validator - Whitelist a new validator\n"
        "/help - Show this help message\n\n"
        "You can send images directly, and the bot will upload them to S3."
    )
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        user = update.effective_user
        error_msg = "🚫 You are not authorized to use this bot.\n\n"
        
        if not user or not user.username:
            error_msg += "❌ **Issue**: You don't have a Telegram username set.\n"
            error_msg += "Please set a username in Telegram Settings → Username, then try again."
        else:
            error_msg += f"❌ **Issue**: Username `{user.username}` is not in the whitelist.\n\n"
            error_msg += "**Possible solutions:**\n"
            error_msg += "1. Contact an administrator to add your username to the whitelist\n"
            error_msg += f"2. Your username should be added to `.env` as: `WHITELISTED_USERS={user.username},...`\n"
            error_msg += f"3. Current chat ID: `{update.effective_chat.id}` (Expected: `{Config.BD_CHANNEL_ID}`)"
        
        await update.message.reply_text(error_msg, parse_mode='Markdown')
        return
    
    help_text = (
        "📖 **Pi Finance BD Bot Help**\n\n"
        "**Commands:**\n"
        "• `/whitelist_validator` - Whitelist a new validator\n"
        "• `/help` - Show this help message\n\n"
        "**Workflow for `/whitelist_validator`:**\n"
        "1. Use `/whitelist_validator` to start\n"
        "2. Follow the prompts to enter:\n"
        "   - Vote pubkey (required)\n"
        "   - Name (required)\n"
        "   - Symbol (required)\n"
        "   - PT image: Upload image OR type 'default' (required)\n"
        "   - YT image: Upload image OR type 'default' (required)\n"
        "   - Organization ID: Enter number OR type 'skip' (optional)\n"
        "   - Node stack: Enter JSON OR type 'skip' (optional)\n"
        "3. Images will be uploaded to S3 with naming: {validator_name}_psol.png or {validator_name}_ysol.png\n"
        "4. The bot will save to Supabase automatically\n\n"
        "**Note:** All images sent will be uploaded to AWS S3."
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')


async def whitelist_validator(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /whitelist_validator command - whitelist a new validator."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        user = update.effective_user
        error_msg = "🚫 You are not authorized to use this bot.\n\n"
        
        if not user or not user.username:
            error_msg += "❌ **Issue**: You don't have a Telegram username set.\n"
            error_msg += "Please set a username in Telegram Settings → Username, then try again."
        else:
            error_msg += f"❌ **Issue**: Username `{user.username}` is not in the whitelist.\n\n"
            error_msg += "**Possible solutions:**\n"
            error_msg += "1. Contact an administrator to add your username to the whitelist\n"
            error_msg += f"2. Your username should be added to `.env` as: `WHITELISTED_USERS={user.username},...`\n"
            error_msg += f"3. Current chat ID: `{update.effective_chat.id}` (Expected: `{Config.BD_CHANNEL_ID}`)"
        
        await update.message.reply_text(error_msg, parse_mode='Markdown')
        return
    
    user_id = update.effective_user.id
    user_sessions[user_id] = {
        "mode": "whitelist_validator",
        "step": "vote_pubkey",
        "data": {}
    }
    
    await update.message.reply_text(
        "🆕 Whitelisting new validator...\n\n"
        "Please send the **vote_pubkey** (required):"
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle callback queries from inline buttons."""
    query = update.callback_query
    await query.answer()
    
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        await query.edit_message_text("🚫 You are not authorized to use this bot.")
        return
    
    # No callbacks needed for new workflow
    await query.edit_message_text("❌ This callback is not supported. Please use `/whitelist_validator` to start.")


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages based on current session state."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        return
    
    user_id = update.effective_user.id
    if user_id not in user_sessions:
        return
    
    session = user_sessions[user_id]
    step = session["step"]
    text = update.message.text.strip()
    
    # Only handle whitelist_validator mode
    if session["mode"] != "whitelist_validator":
        return
    
    if step == "vote_pubkey":
        if not text:
            await update.message.reply_text("❌ Vote pubkey cannot be empty. Please send a valid vote_pubkey:")
            return
        
        # Check if validator already exists
        existing = supabase_client.get_validator_by_vote_pubkey(text)
        if existing:
            await update.message.reply_text(
                f"❌ A validator with vote_pubkey '{text}' already exists.\n"
                "Please use a different vote_pubkey or contact support."
            )
            return
        
        session["data"]["vote_pubkey"] = text
        session["step"] = "name"
        await update.message.reply_text(
            f"✅ Vote pubkey set: **{text}**\n\n"
            "Now please send the **validator name** (e.g., 'Kairos research'):",
            parse_mode='Markdown'
        )
    
    elif step == "name":
        if not text:
            await update.message.reply_text("❌ Name cannot be empty. Please send a valid name:")
            return
        
        session["data"]["name"] = text
        session["step"] = "symbol"
        await update.message.reply_text(
            f"✅ Name set: **{text}**\n\n"
            "Now please send the **symbol** (e.g., 'KAIROS'):",
            parse_mode='Markdown'
        )
    
    elif step == "symbol":
        if not text:
            await update.message.reply_text("❌ Symbol cannot be empty. Please send a valid symbol:")
            return
        
        session["data"]["symbol"] = text
        session["step"] = "pt_image"
        await update.message.reply_text(
            f"✅ Symbol set: **{text}**\n\n"
            "Now please send the **PT image**:\n"
            "• Upload an image, OR\n"
            "• Type 'default' to use the default PT image",
            parse_mode='Markdown'
        )
    
    elif step == "pt_image":
        if text.lower() == "default":
            # Use default PT image URL
            from config import Config
            session["data"]["pt_image_url"] = Config.DEFAULT_PT_IMAGE_URL
            session["step"] = "yt_image"
            await update.message.reply_text(
                f"✅ Using default PT image: {Config.DEFAULT_PT_IMAGE_URL}\n\n"
                "Now please send the **YT image**:\n"
                "• Upload an image, OR\n"
                "• Type 'default' to use the default YT image",
                parse_mode='Markdown'
            )
        else:
            # Wait for image upload
            await update.message.reply_text(
                "Please upload an image for PT image, or type 'default' to use the default image."
            )
    
    elif step == "yt_image":
        if text.lower() == "default":
            # Use default YT image URL
            from config import Config
            session["data"]["yt_image_url"] = Config.DEFAULT_YT_IMAGE_URL
            session["step"] = "organization_id"
            await update.message.reply_text(
                f"✅ Using default YT image: {Config.DEFAULT_YT_IMAGE_URL}\n\n"
                "Now please send the **Organization ID** (optional):\n"
                "• Enter a number, OR\n"
                "• Type 'skip' to leave it blank",
                parse_mode='Markdown'
            )
        else:
            # Wait for image upload
            await update.message.reply_text(
                "Please upload an image for YT image, or type 'default' to use the default image."
            )
    
    elif step == "organization_id":
        if text.lower() == "skip":
            session["step"] = "node_stack"
            await update.message.reply_text(
                "✅ Organization ID skipped.\n\n"
                "Now please send the **Node stack** (optional):\n"
                "• Enter JSON format, OR\n"
                "• Type 'skip' to leave it blank",
                parse_mode='Markdown'
            )
        else:
            try:
                org_id = int(text)
                session["data"]["organization_id"] = org_id
                session["step"] = "node_stack"
                await update.message.reply_text(
                    f"✅ Organization ID set: **{org_id}**\n\n"
                    "Now please send the **Node stack** (optional):\n"
                    "• Enter JSON format, OR\n"
                    "• Type 'skip' to leave it blank",
                    parse_mode='Markdown'
                )
            except ValueError:
                await update.message.reply_text(
                    "❌ Invalid organization ID. Please enter a number or type 'skip':"
                )
    
    elif step == "node_stack":
        if text.lower() == "skip":
            # Complete the entry
            await process_validator_entry(update, session)
        else:
            try:
                node_stack = json.loads(text)
                session["data"]["node_stack"] = node_stack
                # Complete the entry
                await process_validator_entry(update, session)
            except json.JSONDecodeError:
                await update.message.reply_text(
                    "❌ Invalid JSON format. Please enter valid JSON or type 'skip':"
                )


async def handle_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle image messages - upload to S3 and process."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        return
    
    user_id = update.effective_user.id
    
    # Get the largest photo
    photo = update.message.photo[-1] if update.message.photo else None
    if not photo:
        await update.message.reply_text("❌ Could not process image. Please try again.")
        return
    
    # Handle based on session state
    if user_id in user_sessions:
        session = user_sessions[user_id]
        step = session["step"]
        
        # Only handle whitelist_validator mode
        if session["mode"] == "whitelist_validator":
            # Need validator name for file naming
            validator_name = session["data"].get("name")
            if not validator_name:
                await update.message.reply_text(
                    "❌ Please complete the name step first before uploading images."
                )
                return
            
            # Download file
            file = await context.bot.get_file(photo.file_id)
            
            if step == "pt_image":
                # Upload PT image with naming convention
                logger.info(f"Attempting to upload PT image for validator: {validator_name}")
                s3_url = await s3_handler.upload_validator_image_from_telegram(file, validator_name, "psol")
                
                if not s3_url:
                    error_msg = (
                        "❌ Failed to upload PT image to S3.\n\n"
                        "**Possible causes:**\n"
                        "• AWS credentials are incorrect\n"
                        "• IAM user doesn't have s3:PutObject permission\n"
                        "• Bucket name or region is incorrect\n"
                        "• Network connectivity issue\n\n"
                        "**Check:**\n"
                        "• Run `python debug_s3.py` to test S3 configuration\n"
                        "• Check bot logs for detailed error messages\n"
                        "• Verify AWS credentials in .env file"
                    )
                    await update.message.reply_text(error_msg, parse_mode='Markdown')
                    return
                
                session["data"]["pt_image_url"] = s3_url
                session["step"] = "yt_image"
                await update.message.reply_text(
                    f"✅ PT image uploaded!\n\n"
                    f"URL: `{s3_url}`\n\n"
                    "Now please send the **YT image**:\n"
                    "• Upload an image, OR\n"
                    "• Type 'default' to use the default YT image",
                    parse_mode='Markdown'
                )
            
            elif step == "yt_image":
                # Upload YT image with naming convention
                logger.info(f"Attempting to upload YT image for validator: {validator_name}")
                s3_url = await s3_handler.upload_validator_image_from_telegram(file, validator_name, "ysol")
                
                if not s3_url:
                    error_msg = (
                        "❌ Failed to upload YT image to S3.\n\n"
                        "**Possible causes:**\n"
                        "• AWS credentials are incorrect\n"
                        "• IAM user doesn't have s3:PutObject permission\n"
                        "• Bucket name or region is incorrect\n"
                        "• Network connectivity issue\n\n"
                        "**Check:**\n"
                        "• Run `python debug_s3.py` to test S3 configuration\n"
                        "• Check bot logs for detailed error messages\n"
                        "• Verify AWS credentials in .env file"
                    )
                    await update.message.reply_text(error_msg, parse_mode='Markdown')
                    return
                
                session["data"]["yt_image_url"] = s3_url
                session["step"] = "organization_id"
                await update.message.reply_text(
                    f"✅ YT image uploaded!\n\n"
                    f"URL: `{s3_url}`\n\n"
                    "Now please send the **Organization ID** (optional):\n"
                    "• Enter a number, OR\n"
                    "• Type 'skip' to leave it blank",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    "❌ Please follow the workflow. Upload images when prompted for PT or YT image."
                )
        else:
            # Old workflow - just upload generically
            file = await context.bot.get_file(photo.file_id)
            s3_url = s3_handler.upload_from_telegram_file(file)
            
            if not s3_url:
                await send_error_message(update, context, "Failed to upload image to S3. Please try again.")
                return
            
            await update.message.reply_text(f"✅ Image uploaded: {s3_url}")
    else:
        # No active session
        await update.message.reply_text(
            "✅ Image uploaded to S3.\n\n"
            "Use `/whitelist_validator` to start whitelisting a validator."
        )


async def process_validator_entry(update: Update, session: Dict[str, Any]):
    """Process and save the validator entry to Supabase."""
    data = session["data"]
    
    # Validate required fields
    required_fields = ["vote_pubkey", "name", "symbol", "pt_image_url", "yt_image_url"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        await send_error_message(
            update, None,
            f"Missing required fields: {', '.join(missing_fields)}. Please start over with `/whitelist_validator`."
        )
        # Clear session
        user_id = update.effective_user.id
        if user_id in user_sessions:
            del user_sessions[user_id]
        return
    
    # Create validator entry
    result = supabase_client.create_validator_entry(
        vote_pubkey=data["vote_pubkey"],
        name=data["name"],
        symbol=data["symbol"],
        pt_image_url=data["pt_image_url"],
        yt_image_url=data["yt_image_url"],
        organization_id=data.get("organization_id"),
        node_stack=data.get("node_stack")
    )
    
    if result["success"]:
        await update.message.reply_text(
            f"✅ **Success!**\n\n{result['message']}\n\n"
            f"Validator: {data['name']} ({data['symbol']})\n"
            f"Vote Pubkey: `{data['vote_pubkey']}`",
            parse_mode='Markdown'
        )
        # Clear session
        user_id = update.effective_user.id
        if user_id in user_sessions:
            del user_sessions[user_id]
    else:
        await send_error_message(update, None, result["error"])


async def finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /finish command - complete the current entry."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    if not is_authorized(update):
        return
    
    user_id = update.effective_user.id
    if user_id not in user_sessions:
        await update.message.reply_text("❌ No active session. Use `/whitelist_validator` to start.")
        return
    
    session = user_sessions[user_id]
    
    # Only handle whitelist_validator mode
    if session["mode"] == "whitelist_validator":
        # Check if we have all required fields
        required_fields = ["vote_pubkey", "name", "symbol", "pt_image_url", "yt_image_url"]
        missing_fields = [field for field in required_fields if field not in session["data"]]
        
        if missing_fields:
            await update.message.reply_text(
                f"❌ Please complete all required fields before finishing.\n"
                f"Missing: {', '.join(missing_fields)}"
            )
            return
        
        await process_validator_entry(update, session)
    else:
        await update.message.reply_text("❌ Invalid session. Use `/whitelist_validator` to start.")


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /cancel command - cancel current operation."""
    # Check if from BD channel first
    if not is_from_bd_channel(update):
        await reject_non_bd_channel(update, context)
        return
    
    user_id = update.effective_user.id
    if user_id in user_sessions:
        del user_sessions[user_id]
        await update.message.reply_text("❌ Operation cancelled.")
    else:
        await update.message.reply_text("No active operation to cancel.")


def main():
    """Main function to run the bot."""
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        return
    
    # Create application with post_init to clear webhook
    async def post_init(application: Application) -> None:
        """Clear webhook after application initialization."""
        bot = application.bot
        try:
            webhook_info = await bot.get_webhook_info()
            if webhook_info.url:
                logger.info(f"Found existing webhook: {webhook_info.url}. Deleting it...")
                await bot.delete_webhook(drop_pending_updates=True)
                logger.info("Webhook deleted successfully.")
        except Exception as e:
            logger.warning(f"Could not check/delete webhook: {e}")
    
    application = (
        Application.builder()
        .token(Config.TELEGRAM_BOT_TOKEN)
        .post_init(post_init)
        .build()
    )
    
    # Register handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("whitelist_validator", whitelist_validator))
    application.add_handler(CommandHandler("finish", finish))
    application.add_handler(CommandHandler("cancel", cancel))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_image))
    
    # Add error handler for conflict errors
    async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle errors."""
        error = context.error
        if isinstance(error, Exception) and "Conflict" in str(error):
            logger.error(
                "⚠️  Conflict error detected! This usually means:\n"
                "1. Another bot instance is running - stop it first\n"
                "2. A webhook is set up - it will be cleared automatically\n"
                "3. Another process is using the same bot token\n\n"
                "The bot will retry automatically..."
            )
        else:
            logger.error(f"Exception while handling an update: {error}", exc_info=error)
    
    application.add_error_handler(error_handler)
    
    # Start bot
    logger.info("Bot starting...")
    logger.info("Note: drop_pending_updates=True will automatically clear webhooks and pending updates")
    try:
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True  # This automatically clears webhooks and drops pending updates
        )
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        if "Conflict" in str(e):
            logger.error(
                "\n❌ CONFLICT ERROR DETECTED!\n\n"
                "Another bot instance is running or a webhook is active.\n\n"
                "To fix this:\n"
                "1. Stop all other bot instances:\n"
                "   pkill -f 'python.*bot.py'\n"
                "2. Or find and kill the process:\n"
                "   ps aux | grep bot.py\n"
                "   kill <PID>\n"
                "3. Then restart the bot\n"
            )
        else:
            logger.error(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()

