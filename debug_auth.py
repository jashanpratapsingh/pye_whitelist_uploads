"""
Debug script to check authorization configuration.
Run this to verify your .env settings and see what might be wrong.
"""
import os
from dotenv import load_dotenv
from config import Config
from whitelist import whitelist_manager

load_dotenv()

print("="*60)
print("🔍 AUTHORIZATION DEBUG CHECK")
print("="*60)

# Check BD_CHANNEL_ID
print("\n1️⃣ BD Channel ID Check:")
bd_channel_id = Config.BD_CHANNEL_ID
if bd_channel_id:
    print(f"   ✅ BD_CHANNEL_ID is set: {bd_channel_id}")
    print(f"   Type: {type(bd_channel_id).__name__}")
    try:
        bd_channel_id_int = int(bd_channel_id)
        print(f"   ✅ Can be converted to int: {bd_channel_id_int}")
    except ValueError:
        print(f"   ⚠️  Cannot be converted to int (might cause issues)")
else:
    print("   ❌ BD_CHANNEL_ID is NOT set in .env file")

# Check Whitelist
print("\n2️⃣ Whitelist Check:")
whitelisted = Config.WHITELISTED_USERS
if whitelisted:
    print(f"   ✅ Whitelisted users found: {len(whitelisted)} user(s)")
    for i, user in enumerate(whitelisted, 1):
        print(f"      {i}. {user}")
    print(f"\n   Whitelist (normalized): {[u.lower() for u in whitelisted]}")
else:
    print("   ❌ No whitelisted users found!")
    print("   ⚠️  Add usernames to .env: WHITELISTED_USERS=username1,username2")

# Test whitelist manager
print("\n3️⃣ Whitelist Manager Test:")
if whitelisted:
    test_username = whitelisted[0]
    print(f"   Testing with first whitelisted user: {test_username}")
    is_whitelisted = whitelist_manager.is_whitelisted(test_username)
    print(f"   Result: {'✅ Authorized' if is_whitelisted else '❌ Not authorized'}")
    
    # Test with @ prefix
    test_with_at = f"@{test_username}"
    is_whitelisted_at = whitelist_manager.is_whitelisted(test_with_at)
    print(f"   Testing with @ prefix (@{test_username}): {'✅ Authorized' if is_whitelisted_at else '❌ Not authorized'}")
    
    # Test with different case
    test_upper = test_username.upper()
    is_whitelisted_upper = whitelist_manager.is_whitelisted(test_upper)
    print(f"   Testing with uppercase ({test_upper}): {'✅ Authorized' if is_whitelisted_upper else '❌ Not authorized'}")

print("\n" + "="*60)
print("📝 TROUBLESHOOTING TIPS:")
print("="*60)
print("\nIf you're getting 'not authorized' errors:")
print("1. Make sure your Telegram username is in WHITELISTED_USERS in .env")
print("2. Make sure you have a username set in Telegram (Settings → Username)")
print("3. Make sure BD_CHANNEL_ID matches the chat ID from get_group_id.py")
print("4. Check the bot logs for detailed error messages")
print("\nTo get your username:")
print("  - Open Telegram → Settings → Username")
print("  - Copy your username (without @)")
print("  - Add it to .env: WHITELISTED_USERS=your_username")
print("\n" + "="*60)

