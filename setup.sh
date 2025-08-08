#!/bin/bash

# AI-Enhanced Documentation Crawler Setup Script
echo "🚀 Setting up AI-Enhanced Documentation Crawler..."

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "📦 Installing Ollama..."
    brew install ollama
    brew services start ollama
else
    echo "✅ Ollama is already installed"
fi

# Wait for Ollama to start
echo "⏳ Waiting for Ollama to start..."
sleep 5

# Pull required models
echo "🤖 Downloading AI models (this may take a few minutes)..."
ollama pull llama3.2:1b
echo "✅ Downloaded Llama 3.2 1B model"

# Optionally pull larger model
read -p "🤔 Download Llama 3.2 3B model for better quality? (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    ollama pull llama3.2:3b
    echo "✅ Downloaded Llama 3.2 3B model"
fi

# Set up Python virtual environment
echo "🐍 Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate

# Install Python dependencies
echo "📦 Installing Python packages..."
pip install -r requirements.txt

# Make scripts executable
echo "🔧 Setting up permissions..."
chmod +x *.py
chmod +x *.sh

# Test basic setup
echo "🧪 Testing setup..."
source venv/bin/activate
python3 -c "import aiohttp, requests; print('✅ Python dependencies OK')"

if curl -s http://localhost:11434/api/tags &> /dev/null; then
    echo "✅ Ollama API responding"
else
    echo "⚠️ Ollama API not responding - you may need to restart it"
fi

# Install CLI command system-wide
echo "🔧 Installing DocMate CLI command..."
PROJECT_ROOT="$(pwd)"

# Create symlink in /usr/local/bin for system-wide access
if [ -w /usr/local/bin ]; then
    ln -sf "$PROJECT_ROOT/docmate" /usr/local/bin/docmate
    echo "✅ DocMate CLI installed to /usr/local/bin/docmate"
else
    echo "⚠️ Cannot write to /usr/local/bin - you may need sudo:"
    echo "   sudo ln -sf '$PROJECT_ROOT/docmate' /usr/local/bin/docmate"
fi

# Add to PATH for current session
export PATH="$PROJECT_ROOT:$PATH"

echo ""
echo "🎉 Setup complete!"
echo ""
echo "🚀 DocMate CLI is ready! Try these commands:"
echo "  docmate https://docs.openai.com"
echo "  docmate https://docs.anthropic.com --full"
echo "  docmate --list"
echo "  docmate --library"
echo "  docmate --status"
echo ""
echo "📖 Full documentation: See README.md"
echo "🆘 Need help? Run: docmate --help"