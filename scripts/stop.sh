#!/bin/bash

# Trackwise Stop Script
# Stops all services

GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}Stopping Trackwise services...${NC}\n"

# Stop infrastructure
docker-compose -f infra/docker-compose.yml down

echo -e "\n${GREEN}✅ All services stopped${NC}"

