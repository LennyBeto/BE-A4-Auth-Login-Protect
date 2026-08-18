# Auth API — Login & Protect

A FastAPI service using Supabase as an Identity Provider: user signup/login/logout via Supabase Auth, and JWT-protected routes verified against Supabase on every request.

## Setup

```bash
cp .env.example .env
```

Fill in `.env` with your own Supabase project's values (Project Settings → API in your Supabase dashboard):

| Variable | Description |
|---|---|
| `SUPABASE_URL` | Your Supabase project URL |
| `SUPABASE_KEY` | Your Supabase anon public key |
| `PORT` | Local port (default 8000) |

`.env` is gitignored — never commit real credentials.

## Running it

```bash
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Interactive docs (with bearer-token authorization) at `http://localhost:8000/docs`.

## API reference

| Method | Path                  | Auth required | Description                          | Success | Errors   |
|--------|-----------------------|----------------|---------------------------------------|---------|----------|
| POST   | `/auth/signup`        | No             | Create a new account                  | 201     | 400      |
| POST   | `/auth/login`         | No             | Authenticate, receive tokens          | 200     | 400, 401 |
| POST   | `/auth/logout`        | Yes            | Invalidate the current session        | 204     | 401      |
| GET    | `/public/info`        | No             | Public, unauthenticated data          | 200     | —        |
| GET    | `/protected/profile`  | Yes            | Current user's profile                | 200     | 401      |
| GET    | `/protected/dashboard`| Yes            | Second protected route (proves reuse) | 200     | 401      |

## Example requests

```bash
curl -i -X POST http://localhost:8000/auth/signup -H "Content-Type: application/json" -d '{"email":"test@example.com","password":"password123"}'
```

```bash
curl -i -X POST http://localhost:8000/auth/login -H "Content-Type: application/json" -d '{"email":"test@example.com","password":"password123"}'
```

```bash
curl -i http://localhost:8000/protected/profile -H "Authorization: Bearer <ACCESS_TOKEN>"
```

## Architecture

Token verification lives in a single reusable FastAPI dependency (`auth.py::get_current_user`), applied to every protected route via `Depends(get_current_user)`. This keeps verification logic in one place — adding a new protected route means adding the dependency, not duplicating header-parsing/Supabase-call logic.

## Swagger UI

![Swagger UI with bearer auth](docs/swagger-auth-screenshot-1.png)

## Note on email confirmation

By default, Supabase requires email confirmation before a new account can log in. For local development, this can be disabled in the Supabase dashboard under Authentication → Providers → Email.