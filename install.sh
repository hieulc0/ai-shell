#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_DIR="/usr/local/lib/ai-shell"
BIN_PATH="/usr/local/bin/ai"

echo "Installing ai-shell..."

pip install -r "$SCRIPT_DIR/requirements.txt" --quiet

sudo mkdir -p "$LIB_DIR"
sudo cp -r "$SCRIPT_DIR/ai_shell/." "$LIB_DIR/"

sudo tee "$BIN_PATH" > /dev/null <<'EOF'
#!/usr/bin/env bash
exec python3 /usr/local/lib/ai-shell/main.py "$@"
EOF

sudo chmod +x "$BIN_PATH"

if [ -f "$SCRIPT_DIR/.env" ]; then
    sudo cp "$SCRIPT_DIR/.env" "$LIB_DIR/.env"
fi

echo "Done! Run \`ai --setup\` to add your Groq API key."
echo "Or set GROQ_API_KEY in your environment."
