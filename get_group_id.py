"""
Script to get your BD group/channel ID using your own bot.
Run this script, then send a message in your BD group/channel to get the ID.
"""
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TELEGRAM_BOT_TOKEN:
    print("❌ TELEGRAM_BOT_TOKEN not found in .env file")
    print("   Please add your bot token to the .env file first.")
    exit(1)

async def get_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Print the chat ID when a message is received."""
    chat = update.effective_chat
    chat_id = chat.id
    chat_type = chat.type
    chat_title = getattr(chat, 'title', 'N/A')
    
    print("\n" + "="*60)
    print("✅ CHAT ID FOUND!")
    print("="*60)
    print(f"Chat ID: {chat_id}")
    print(f"Chat Type: {chat_type}")
    print(f"Chat Title: {chat_title}")
    print("="*60)
    print(f"\n📝 Add this to your .env file:")
    print(f"BD_CHANNEL_ID={chat_id}")
    print("\n✅ Done! You can stop the script now (Ctrl+C)")
    
    # Also reply in the chat
    await update.message.reply_text(
        f"✅ **Chat ID Found!**\n\n"
        f"Chat ID: `{chat_id}`\n"
        f"Type: {chat_type}\n"
        f"Title: {chat_title}\n\n"
        f"Add this to your `.env` file:\n"
        f"`BD_CHANNEL_ID={chat_id}`",
        parse_mode='Markdown'
    )

def main():
    print("🤖 Starting bot to get chat ID...")
    print("\n📝 Instructions:")
    print("1. Make sure your bot is added to your BD group/channel")
    print("2. Make sure the bot has permission to read messages")
    print("3. Send ANY message in that group/channel")
    print("4. The chat ID will be printed here and sent to the group")
    print("5. Press Ctrl+C to stop\n")
    print("⏳ Waiting for messages...\n")
    
    try:
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        application.add_handler(MessageHandler(filters.ALL, get_chat_id))
        
        print("✅ Bot is running. Send a message in your BD group/channel now...\n")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure:")
        print("   - Your bot token is correct in .env")
        print("   - You have internet connection")
        print("   - The bot is properly configured")

if __name__ == "__main__":
    main()

