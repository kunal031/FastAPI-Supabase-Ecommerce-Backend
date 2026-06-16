# FastAPI Supabase Ecommerce API

Backend ecommerce API built with FastAPI and Supabase.

## Features

- `POST /signup` and `POST /login`
- `POST /auth/signup` and `POST /auth/login`
- `GET /auth/me`
- Public product listing
- Admin-only product create, update, and delete
- Authenticated cart endpoints
- Authenticated checkout/order creation

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill `.env` with Supabase project values, then run `supabase/schema.sql` in the Supabase SQL editor.

## Run

```bash
uvicorn app.main:app --reload
```

## Test

```bash
.venv/bin/pytest -q
```
