# FastAPI Supabase Ecommerce API

Small ecommerce backend with FastAPI and Supabase:

- `POST /auth/signup`
- `POST /auth/login`
- `POST /signup` and `POST /login` aliases for the required root auth routes
- `GET /auth/me`
- Product listing plus admin-only product create/update/delete
- Authenticated cart endpoints
- Authenticated order creation from cart

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env` with your Supabase project URL, anon key, and service role key.

Run the SQL in `supabase/schema.sql` in the Supabase SQL editor.

Start the API:

```bash
uvicorn app.main:app --reload
```

Open API docs at `http://127.0.0.1:8000/docs`.

## Auth

Signup:

```bash
curl -X POST http://127.0.0.1:8000/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@example.com","password":"secret123","full_name":"Customer One"}'
```

Login:

```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email":"customer@example.com","password":"secret123"}'
```

Protected requests use the returned token:

```bash
curl http://127.0.0.1:8000/auth/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

Admin product writes require the Supabase user metadata role to be `admin`.
The same auth handlers are also available under `/auth/signup`, `/auth/login`, and `/auth/me`.
