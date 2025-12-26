#!/bin/bash

# Trackwise Start Script
# Starts all services for development

set -e

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🚀 Starting Trackwise...${NC}\n"

# Start infrastructure if not running
if ! docker ps | grep -q trackwise-postgres; then
    echo "Starting infrastructure services..."
    docker-compose -f infra/docker-compose.yml up -d
    sleep 3
fi

echo -e "${GREEN}✓ Infrastructure is running${NC}\n"

# Start the development servers
echo "Starting development servers..."
echo "Press Ctrl+C to stop all services"
echo ""

npm run dev

