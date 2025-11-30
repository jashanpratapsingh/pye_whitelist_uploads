#!/bin/bash

# Installation script to handle dependency conflicts
# This script installs packages in the correct order to avoid conflicts

echo "🔧 Installing dependencies in correct order..."

# Step 1: Install gotrue 2.10.0 first (fixes proxy argument issue)
echo "📦 Step 1: Installing gotrue 2.10.0..."
pip install "gotrue>=2.10.0,<2.11.0"

# Step 2: Install python-telegram-bot 22.5+ (fixes Python 3.13 compatibility)
echo "📦 Step 2: Installing python-telegram-bot (version 22.5+ for Python 3.13 support)..."
pip install --upgrade "python-telegram-bot>=22.0"

# Step 3: Install other dependencies
echo "📦 Step 3: Installing other dependencies..."
pip install python-dotenv==1.0.0 boto3==1.34.0 requests==2.31.0

# Step 4: Install supabase (will downgrade gotrue, but we'll fix it)
echo "📦 Step 4: Installing supabase..."
pip install supabase==2.3.0

# Step 5: Reinstall gotrue 2.10.0 to fix the proxy issue
echo "📦 Step 5: Reinstalling gotrue 2.10.0 to fix compatibility..."
pip install --force-reinstall --no-deps "gotrue>=2.10.0,<2.11.0"
pip install "gotrue>=2.10.0,<2.11.0"

# Step 6: Ensure python-telegram-bot is at the right version
echo "📦 Step 6: Ensuring python-telegram-bot is up to date..."
pip install --upgrade "python-telegram-bot>=22.0"

echo "✅ Installation complete!"
echo ""
echo "⚠️  Note: You may see dependency warnings, but all packages work together."
echo "   - gotrue 2.10.0 fixes the proxy argument issue"
echo "   - python-telegram-bot 22.5+ fixes Python 3.13 compatibility"

