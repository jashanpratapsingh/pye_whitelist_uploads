# How to Get Your BD Group/Channel ID

The bot now works **only** in your BD Telegram group/channel. You need to get the chat ID of that group.

## Method 1: Using Your Own Bot (Recommended - Easiest)

This is the most reliable method and doesn't require adding other bots.

1. Make sure your bot token is in your `.env` file:
   ```env
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ```

2. Make sure your bot is added to your BD group/channel

3. Run the script:
   ```bash
   python get_group_id.py
   ```

4. Send **any message** in your BD group/channel (e.g., "test")

5. The script will print the chat ID in the terminal and the bot will also reply in the group

6. Copy the ID and add it to your `.env` file:
   ```env
   BD_CHANNEL_ID=-1001234567890
   ```

7. Press `Ctrl+C` to stop the script

**This method works best because:**
- ✅ Uses your own bot (no need to add other bots)
- ✅ Works in both groups and channels
- ✅ No permission issues
- ✅ Shows the ID both in terminal and in the chat

## Method 2: Using @RawDataBot

1. Add [@RawDataBot](https://t.me/RawDataBot) to your BD group
2. Make sure it has permission to read messages
3. Send any message in the group
4. The bot will reply with JSON data
5. Look for `"chat":{"id":-1001234567890}`
6. Copy the ID number (the negative number)

## Method 3: Forward a Message

1. In your BD group, find a message that was **sent in that group** (not forwarded into it)
2. Long-press the message → Forward
3. Forward it to [@userinfobot](https://t.me/userinfobot)
4. Look for `"forward_origin": {"type": "chat", "chat": {"id": -1001234567890}}`
5. Copy the ID number

## Method 4: Using Telegram Web/Desktop

1. Open your BD group in Telegram Web or Desktop
2. Look at the URL - it might contain the chat ID
3. Or use browser developer tools to inspect network requests

## Add to .env File

Once you have the ID, add it to your `.env` file:

```env
BD_CHANNEL_ID=-1001234567890
```

**Important Notes:**
- The ID is usually a **negative number** (starts with `-`)
- For groups, it starts with `-100`
- For channels, it also starts with `-100`
- Don't include any spaces or quotes

## Verify It Works

After adding the bot to your BD group and setting the ID:

1. The bot will **only respond** in that specific group
2. Messages in DMs or other groups will be **silently ignored**
3. Only whitelisted users in the BD group can use the bot

## Troubleshooting

**Bot not responding in group:**
- Check that BD_CHANNEL_ID matches exactly (including the minus sign)
- Make sure the bot is added as a member/admin of the group
- Verify the bot has permission to read messages

**Getting wrong ID:**
- Make sure you're getting the **group/channel ID**, not a user ID
- Group/channel IDs are negative numbers
- User IDs are positive numbers

