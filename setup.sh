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

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📚 Quick start commands:"
echo "  source venv/bin/activate"
echo "  ./test-simple.py https://docs.example.com --ai-process"
echo ""
echo "📖 Full documentation: See README.md"