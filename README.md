# Pi Finance Telegram Bot for Supabase Updates

A Telegram bot that allows authorized BD team members to update Supabase entries directly from Telegram, with automatic image uploads to AWS S3.

## Features

- ✅ **BD Group/Channel Only**: Bot works exclusively in your specified BD Telegram group/channel
- ✅ **Whitelist-based Authorization**: Only whitelisted Telegram usernames can use the bot
- ✅ **Supabase Integration**: Direct updates to Supabase database
- ✅ **AWS S3 Image Uploads**: Automatic upload of images from Telegram to S3
- ✅ **Error Handling**: User-friendly error messages sent back to Telegram
- ✅ **Multi-step Workflow**: Guided process for whitelisting validators
- ✅ **Validation**: Automatic validation (e.g., vote_pubkey uniqueness, JSON format)

## Setup Instructions

### 1. Prerequisites

- Python 3.8 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/botfather))
- Supabase project URL and API key
- AWS account with S3 bucket and access credentials
- Telegram channel ID for BD team

### 2. Installation

```bash
# Clone or navigate to the project directory
cd telegram_bot_supabase_pye_finance

# Install dependencies (use the installation script to handle conflicts)
./install_dependencies.sh

# OR install manually:
# pip install "gotrue>=2.10.0,<2.11.0"
# pip install python-telegram-bot==20.6 python-dotenv==1.0.0 boto3==1.34.0 requests==2.31.0
# pip install supabase==2.3.0
# pip install --force-reinstall "gotrue>=2.10.0,<2.11.0"
```

**Note**: Due to dependency conflicts between packages, use `install_dependencies.sh` instead of `pip install -r requirements.txt`. The script installs packages in the correct order to avoid conflicts.

### 3. Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` and fill in all required values:

```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
BD_CHANNEL_ID=your_bd_channel_id_here

# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key

# AWS S3 Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1
S3_BUCKET_NAME=your_bucket_name

# Whitelist (comma-separated Telegram usernames without @)
WHITELISTED_USERS=username1,username2,username3
```

### 4. Get Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token and add it to `.env`

### 5. Get BD Group/Channel ID

**Important**: The bot works **only** in your BD Telegram group/channel. You must get the chat ID:

1. Add [@userinfobot](https://t.me/userinfobot) to your BD group/channel
2. It will automatically show the chat ID (looks like `-1001234567890`)
3. Copy the ID (it's a negative number)
4. Add it to `.env` as `BD_CHANNEL_ID=-1001234567890`

**Note**: The bot will **silently ignore** all messages from DMs or other groups/channels. It only responds in the specified BD group.

### 6. Supabase Setup

1. Go to your Supabase project dashboard
2. Navigate to Settings > API
3. Copy the Project URL and anon/public key
4. Add them to `.env`

**Important**: Ensure your Supabase table is named `validator_metadata_configs` with the following columns:
- `vote_pubkey` (varchar, primary key) - Required
- `name` (varchar) - Required
- `symbol` (varchar) - Required
- `pt_image_url` (varchar) - Required
- `yt_image_url` (varchar) - Required
- `organization_id` (int2) - Optional
- `node_stack` (jsonb) - Optional

### 7. AWS S3 Setup

1. Create an S3 bucket in AWS Console
2. Configure bucket permissions for public read access (for images)
3. Create an IAM user with S3 upload permissions
4. Generate access keys for the IAM user
5. Add credentials to `.env`

**S3 Bucket Policy Example** (for public read):
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::your-bucket-name/*"
        }
    ]
}
```

### 8. Whitelist Users

Add Telegram usernames (without @) to the `WHITELISTED_USERS` in `.env`, separated by commas:

```env
WHITELISTED_USERS=jashanpratapsingh,bd_user1,bd_user2
```

## Running the Bot

```bash
python bot.py
```

The bot will start polling for messages. Keep this process running.

## Usage

### For BD Team Members

1. **Start the bot**: Send `/start` to the bot
2. **Whitelist validator**: Use `/whitelist_validator` command
   - Follow prompts to enter:
     - Vote pubkey (required)
     - Name (required)
     - Symbol (required)
     - PT image: Upload image OR type "default" (required)
     - YT image: Upload image OR type "default" (required)
     - Organization ID: Enter number OR type "skip" (optional)
     - Node stack: Enter JSON OR type "skip" (optional)
3. **Send images**: When prompted, upload images directly - they'll be uploaded to S3 with naming: `{validator_name}_psol.png` or `{validator_name}_ysol.png`
4. **Default images**: Type "default" to use default images from `https://assets.pye.fi/ysol_psol_logos/`
5. **Finish**: The bot automatically completes when all required fields are provided, or use `/cancel` to abort

### Commands

- `/start` - Start the bot and see welcome message
- `/help` - Show help and available commands
- `/whitelist_validator` - Whitelist a new validator
- `/cancel` - Cancel the current operation

## Workflow Example

1. User sends `/whitelist_validator`
2. Bot asks for vote_pubkey → User sends "ABC123..."
3. Bot asks for name → User sends "Kairos research"
4. Bot asks for symbol → User sends "KAIROS"
5. Bot asks for PT image → User uploads image (or types "default")
   - Image uploaded as: `kairos_research_psol.png` to `s3://pye-public-assets-jashan/ysol_psol_logo/`
6. Bot asks for YT image → User types "default"
   - Uses default URL: `https://assets.pye.fi/ysol_psol_logos/sol_ysol.png`
7. Bot asks for Organization ID → User types "skip"
8. Bot asks for Node stack → User types "skip"
9. Bot validates data, uploads images to S3, saves to Supabase
10. Bot sends success message with validator details

## Error Handling

The bot automatically handles:
- Vote pubkey uniqueness validation (checks if validator already exists)
- Organization ID integer validation
- Node stack JSON format validation
- Supabase constraint violations
- S3 upload failures
- Missing required fields
- Unauthorized access attempts

All errors are sent back to the user in Telegram with clear messages.

## Image Upload Details

- **S3 Bucket**: `pye-public-assets-jashan`
- **S3 Folder**: `ysol_psol_logo/`
- **File Naming**: 
  - PT images: `{normalized_validator_name}_psol.png`
  - YT images: `{normalized_validator_name}_ysol.png`
- **Name Normalization**: Lowercase, spaces replaced with underscores
  - Example: "Kairos research" → "kairos_research"
- **Default Images**:
  - PT: `https://assets.pye.fi/ysol_psol_logos/sol_psol.png`
  - YT: `https://assets.pye.fi/ysol_psol_logos/sol_ysol.png`

## Project Structure

```
telegram_bot_supabase_pye_finance/
├── bot.py                 # Main bot implementation
├── config.py              # Configuration management
├── whitelist.py           # Whitelist management
├── supabase_client.py     # Supabase integration
├── s3_handler.py          # AWS S3 image uploads
├── requirements.txt        # Python dependencies
├── .env.example          # Environment variables template
└── README.md             # This file
```

## Troubleshooting

### Bot not responding
- Check that bot token is correct
- Ensure bot is running (`python bot.py`)
- Verify bot is added to the channel

### Supabase errors
- Check Supabase URL and key
- Verify table name is `validator_metadata_configs`
- Check column names match expected schema
- Ensure vote_pubkey is unique (primary key constraint)

### S3 upload failures
- Verify AWS credentials are correct
- Check bucket name and region
- Ensure IAM user has upload permissions
- Verify bucket allows public read (for image URLs)

### Authorization issues
- Check username is in whitelist (case-insensitive)
- Ensure username doesn't have @ symbol in .env
- Verify user has a Telegram username set
- Make sure the message is coming from the BD group (not DMs or other groups)
- Verify BD_CHANNEL_ID is set correctly in .env

## Security Notes

- Never commit `.env` file to version control
- Keep AWS credentials secure
- Regularly rotate API keys
- Monitor bot usage for unauthorized access
- Consider adding rate limiting for production use

## Future Enhancements

- Database-backed whitelist management
- Admin commands to add/remove users
- Bulk update capabilities
- Image compression before upload
- Support for multiple stake types
- Audit logging

## Support

For issues or questions, contact the development team.

