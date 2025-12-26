#!/bin/bash

# Trackwise Setup Script
# This script sets up the development environment

set -e

echo "🚀 Setting up Trackwise development environment..."

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "\n${BLUE}Checking prerequisites...${NC}"

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ and try again."
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.11+ and try again."
    exit 1
fi

if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker and try again."
    exit 1
fi

echo -e "${GREEN}✓ All prerequisites are installed${NC}"

# Install Node.js dependencies
echo -e "\n${BLUE}Installing Node.js dependencies...${NC}"
npm install

# Setup web app
echo -e "\n${BLUE}Setting up web app...${NC}"
cd apps/web
if [ ! -f .env.local ]; then
    cp .env.local.example .env.local
    echo -e "${GREEN}✓ Created .env.local${NC}"
fi
npm install
cd ../..

# Setup API
echo -e "\n${BLUE}Setting up API...${NC}"
cd apps/api
if [ ! -f .env ]; then
    cp .env.example .env
    echo -e "${GREEN}✓ Created .env${NC}"
fi

if [ ! -d .venv ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv .venv
fi

echo "Installing Python dependencies..."
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
deactivate
cd ../..

# Setup shared package
echo -e "\n${BLUE}Setting up shared package...${NC}"
cd packages/shared
npm install
cd ../..

# Start infrastructure
echo -e "\n${BLUE}Starting infrastructure services...${NC}"
docker-compose -f infra/docker-compose.yml up -d

# Wait for services to be ready
echo -e "\n${BLUE}Waiting for services to be ready...${NC}"
sleep 5

# Check if postgres is ready
until docker exec trackwise-postgres pg_isready -U trackwise > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done
echo -e "${GREEN}✓ PostgreSQL is ready${NC}"

# Run migrations
echo -e "\n${BLUE}Running database migrations...${NC}"
cd apps/api
source .venv/bin/activate
alembic upgrade head
deactivate
cd ../..

echo -e "\n${GREEN}✅ Setup complete!${NC}"
echo -e "\n${YELLOW}Next steps:${NC}"
echo "1. Start the API: cd apps/api && source .venv/bin/activate && make dev"
echo "2. Start the web app: cd apps/web && npm run dev"
echo "3. Or run both: npm run dev (from root)"
echo ""
echo "📱 Web App: http://localhost:3000"
echo "🔌 API: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "🗄️  MinIO Console: http://localhost:9001"

