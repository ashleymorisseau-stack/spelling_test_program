#!/bin/bash
# Installation script for Spelling Test Program dependencies

echo "Installing dependencies for Spelling Test Program..."
echo "Note: pygame is optional - the program will work without it"

# Try to install pygame
pip3 install pygame

if [ $? -eq 0 ]; then
    echo "pygame installed successfully - you'll have sound effects!"
else
    echo "pygame installation failed - the program will use system beep instead"
    echo "This is perfectly fine for NVDA users"
fi

echo "Installation complete!"
echo "Run the program with: python3 spelling_test.py"
