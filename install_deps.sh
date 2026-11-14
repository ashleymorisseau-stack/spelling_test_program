#!/bin/bash
# Installation script for Spelling Test Program dependencies

echo "Installing dependencies for Spelling Test Program..."
echo "Note: wxPython is required for the GUI window."
echo "Note: pygame is optional - the program will work without it"

# Install wxPython (required)
pip3 install wxPython

if [ $? -eq 0 ]; then
    echo "wxPython installed successfully!"
else
    echo "wxPython installation failed - the program cannot start without it"
    echo "Try: pip3 install wxPython"
    exit 1
fi

# Try to install pygame (optional, for chime/buzzer sounds)
pip3 install pygame

if [ $? -eq 0 ]; then
    echo "pygame installed successfully - you'll have sound effects!"
else
    echo "pygame installation failed - the program will use system beep instead"
    echo "This is perfectly fine for NVDA users"
fi

echo "Installation complete!"
echo "Run the program with: python3 spelling_test.py"
