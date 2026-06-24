#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIB_DIR="/usr/local/lib/ai-shell"
VENV_DIR="$LIB_DIR/venv"
BIN_PATH="/usr/local/bin/ai"

echo "Installing ai-shell..."

sudo mkdir -p "$LIB_DIR"
sudo cp -r "$SCRIPT_DIR/ai_shell" "$LIB_DIR/"

if [ -f "$SCRIPT_DIR/.env" ]; then
    sudo cp "$SCRIPT_DIR/.env" "$LIB_DIR/.env"
fi

# Create a dedicated venv so we never touch system Python
sudo python3 -m venv "$VENV_DIR"
sudo "$VENV_DIR/bin/pip" install -r "$SCRIPT_DIR/requirements.txt" --quiet

sudo tee "$BIN_PATH" > /dev/null <<EOF
#!/usr/bin/env bash
exec "$VENV_DIR/bin/python3" "$LIB_DIR/ai_shell/main.py" "\$@"
EOF

sudo chmod +x "$BIN_PATH"

echo "Done! Run \`ai --setup\` to add your Groq API key."
echo "Or set GROQ_API_KEY in your environment."
