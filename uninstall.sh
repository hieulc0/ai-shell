#!/usr/bin/env bash
set -e

echo "Uninstalling ai-shell..."
sudo rm -rf /usr/local/lib/ai-shell
sudo rm -f /usr/local/bin/ai
echo "Done. Config at ~/.config/ai-shell was left intact."
echo "To remove config: rm -rf ~/.config/ai-shell"
