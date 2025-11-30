#!/bin/bash

# Script to stop all running bot instances

echo "🛑 Stopping all bot instances..."

# Find and kill bot processes
pkill -f "python.*bot.py" 2>/dev/null

# Wait a moment
sleep 1

# Check if any are still running
if pgrep -f "python.*bot.py" > /dev/null; then
    echo "⚠️  Some processes may still be running. Force killing..."
    pkill -9 -f "python.*bot.py" 2>/dev/null
    sleep 1
fi

# Final check
if pgrep -f "python.*bot.py" > /dev/null; then
    echo "❌ Some processes are still running. Manual intervention needed:"
    ps aux | grep "python.*bot.py" | grep -v grep
    echo ""
    echo "Kill them manually with: kill <PID>"
else
    echo "✅ All bot instances stopped successfully!"
fi

