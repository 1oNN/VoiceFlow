# Contributing

Contributions are welcome.

## Setup

Fork the repo, clone it, set up the dev environment (see README).

## Making changes

- Backend: Python, use Black for formatting (`black app/`), Ruff for linting (`ruff check app/`)
- Frontend: JavaScript/React, ESLint is set up, Prettier via Next.js

Code should be readable. Comments only if the "why" isn't obvious.

## Testing

Run tests before opening a PR:
```bash
cd backend && pytest
cd frontend && npm run test
```

## Commits

Clear, descriptive commit messages. "Add X" or "Fix Y", not "updates".

## Opening a PR

Describe what changed and why. Link any related issues. Keep commits clean. If tests fail, fix them.

That's it.
