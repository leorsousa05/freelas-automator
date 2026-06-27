# Proposal: Update AGENTS.md from Scratch

## Motivation
The existing `AGENTS.md` is outdated and doesn't reflect the current state of the codebase. Specifically:
- It claims there are no frontend tests, whereas Vitest and React Testing Library are configured and in use.
- It details a simple frontend caching strategy utilizing `useRef`, whereas the project has evolved to use **Zustand** (for global state management like auth and accounts) and **TanStack React Query** (for api data fetching and query caching).
- It lacks details about a11y helpers, motion configurations, and the updated folder layout.

To prevent future AI agents from making wrong design decisions or writing redundant caching code, we need to rewrite `AGENTS.md` from scratch to serve as an accurate, single source of truth.

## Scope
- Analyze the backend and frontend structures to verify directories and components.
- Document all core technologies, including FastAPI, SQLAlchemy 2.0, Playwright, Zustand, TanStack React Query, Vitest, and Pytest.
- Document style guidelines, architecture details, and common pitfalls for both backend and frontend.
- Document security rules, specifically regarding password encryption (Fernet AES-128) and cookie storage.

## Constraints
- Do not make any functional code changes in this ticket.
- Retain the structure and clarity required for LLM agent prompt ingestion.
