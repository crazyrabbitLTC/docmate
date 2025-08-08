#!/bin/bash

# Start Firecrawl services
echo "🚀 Starting Firecrawl services..."

cd firecrawl

# Build containers if not already built
echo "📦 Building Docker containers..."
docker compose build --no-cache

# Start services
echo "🔄 Starting services..."
docker compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check if API is responding
echo "🔍 Checking API health..."
if curl -s http://localhost:3002/health > /dev/null; then
    echo "✅ Firecrawl is running at http://localhost:3002"
    echo ""
    echo "📚 Ready to crawl documentation!"
    echo "Usage examples:"
    echo "  ./crawl-docs.py https://docs.example.com                    # Scrape single page"
    echo "  ./crawl-docs.py https://docs.example.com --crawl            # Crawl entire site"
    echo "  ./crawl-docs.py https://docs.example.com --crawl --max-pages 100  # Crawl up to 100 pages"
else
    echo "❌ Firecrawl API is not responding"
    echo "Check logs with: cd firecrawl && docker compose logs"
fi