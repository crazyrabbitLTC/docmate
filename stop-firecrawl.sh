#!/bin/bash

# Stop Firecrawl services
echo "🛑 Stopping Firecrawl services..."

cd firecrawl
docker compose down

echo "✅ Firecrawl services stopped"