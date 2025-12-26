#!/bin/bash

# Trackwise Reset Script
# Resets the database and infrastructure (WARNING: Deletes all data)

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${RED}⚠️  WARNING: This will delete all data!${NC}"
read -p "Are you sure you want to reset? (yes/no) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cancelled."
    exit 1
fi

echo -e "\n${YELLOW}Stopping services and removing volumes...${NC}"
docker-compose -f infra/docker-compose.yml down -v

echo -e "\n${YELLOW}Starting fresh services...${NC}"
docker-compose -f infra/docker-compose.yml up -d

echo -e "\n${YELLOW}Waiting for services...${NC}"
sleep 5

until docker exec trackwise-postgres pg_isready -U trackwise > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done

echo -e "\n${YELLOW}Running migrations...${NC}"
cd apps/api
source .venv/bin/activate
alembic upgrade head
deactivate
cd ../..

echo -e "\n${GREEN}✅ Reset complete!${NC}"

