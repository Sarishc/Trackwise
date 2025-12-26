# Contributing to Trackwise

Thank you for your interest in contributing to Trackwise!

## Development Setup

1. Follow the setup instructions in [README.md](README.md)
2. Create a new branch for your feature: `git checkout -b feature/my-feature`
3. Make your changes
4. Test your changes thoroughly
5. Submit a pull request

## Code Style

### TypeScript/JavaScript
- Use TypeScript for all new code
- Follow the existing code style
- Run `npm run lint` before committing

### Python
- Follow PEP 8 style guide
- Use type hints
- Run `make lint` in `apps/api` before committing

## Commit Messages

Use conventional commits format:

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, etc.)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

Example: `feat: add task filtering by project`

## Pull Request Process

1. Update documentation if needed
2. Add tests for new features
3. Ensure all tests pass
4. Update the README.md if needed
5. Request review from maintainers

## Project Structure

```
trackwise/
├── apps/
│   ├── web/          # Next.js frontend
│   └── api/          # FastAPI backend
├── packages/
│   └── shared/       # Shared types
├── infra/           # Infrastructure configs
└── scripts/         # Utility scripts
```

## Adding New Features

### Frontend (apps/web)
1. Create components in `src/components/`
2. Add pages in `src/app/`
3. Use TanStack Query for API calls
4. Follow shadcn/ui patterns for UI components

### Backend (apps/api)
1. Define routes in `app/routes/`
2. Create models in `app/models/`
3. Add migrations: `make migration MESSAGE="description"`
4. Update shared types in `packages/shared/` if needed

## Testing

### Web App
```bash
cd apps/web
npm run test
```

### API
```bash
cd apps/api
make test
```

## Questions?

Open an issue or reach out to the maintainers.

