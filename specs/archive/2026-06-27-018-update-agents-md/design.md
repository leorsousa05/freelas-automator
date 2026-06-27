# Design Specification: AGENTS.md Rewrite

## Architecture & Layout of AGENTS.md

The updated [AGENTS.md](file:///home/arch/codes/freelas-automator/AGENTS.md) will be structured as follows:

1. **Project Overview**: High-level functionality and application goals (monitoring and interacting with 99freelas.com.br).
2. **Language Note**: Specification of language barriers (English for code/vars, Portuguese for UI/docs).
3. **Technology Stack**: Tabular reference updated with:
   - Backend: Python, FastAPI, SQLAlchemy 2.0, Pydantic v2, Playwright, APScheduler.
   - Frontend: React 18, TypeScript, Vite, Tailwind CSS, TanStack React Query, Zustand, Framer Motion.
   - Testing: Pytest (backend) and Vitest + React Testing Library (frontend).
4. **Project Structure**: Updated directory tree including frontend stores (`stores/`), context (`contexts/`), lib (`lib/a11y.ts`, `lib/motion.ts`), tests (`__tests__/`), and specs directories.
5. **Environment Variables**: Necessary env files (`DATABASE_URL`, `ENCRYPTION_KEY`, `TWOCAPTCHA_API_KEY`, etc.).
6. **Build & Run Commands**: Local development commands for both backend and frontend.
7. **Testing**: 
   - Backend: `pytest` instructions.
   - Frontend: `npm run test` (Vitest) instructions.
8. **Code Style & Conventions**:
   - Backend: FastAPI dependencies, SQLAlchemy 2.0 declarative models, Pydantic v2 schemas, Log formats.
   - Frontend: Component rules, Zustand stores usage, TanStack Query hooks and caching rules.
9. **Architecture Details**:
   - Playwright Browser Context Pool.
   - Background Sync Scheduler.
   - Scraper logic and helper contexts (`with_authenticated_page`).
   - Caching Strategy: TanStack Query for server state, Zustand for client/auth state.
10. **Security Rules**: Encryption details (Fernet AES-128 key length, DB fields) and CORS rules.
11. **Common Pitfalls**: Browser context leakage, UUID type mapping in SQLite/Postgres, state sync issues.

## Mapping of Files to Create/Modify
```
. (project root)
└── AGENTS.md  [MODIFIED - completely rewritten]
```

## Data & State Caching Guidelines
We will document the actual caching pattern:
- **Server State**: Managed via `@tanstack/react-query` with explicit `staleTime` and caching options.
- **Client State / Auth / Account Selection**: Managed via Zustand stores under `frontend/src/stores/`.
