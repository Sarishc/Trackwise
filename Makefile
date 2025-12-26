.PHONY: help setup dev start stop reset clean

help:
	@echo "Trackwise - Available commands:"
	@echo "  make setup    - Initial setup (install dependencies, create env files, start services)"
	@echo "  make dev      - Start development servers"
	@echo "  make start    - Start all services"
	@echo "  make stop     - Stop all services"
	@echo "  make reset    - Reset database and infrastructure (WARNING: deletes all data)"
	@echo "  make clean    - Clean build artifacts and caches"

setup:
	@chmod +x scripts/setup.sh
	@./scripts/setup.sh

dev:
	@npm run dev

start:
	@chmod +x scripts/start.sh
	@./scripts/start.sh

stop:
	@chmod +x scripts/stop.sh
	@./scripts/stop.sh

reset:
	@chmod +x scripts/reset.sh
	@./scripts/reset.sh

clean:
	@echo "Cleaning build artifacts..."
	@rm -rf apps/web/.next
	@rm -rf apps/web/out
	@rm -rf packages/shared/dist
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✓ Clean complete"

