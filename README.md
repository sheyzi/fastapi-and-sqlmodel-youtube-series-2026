# FastAPI + SQLModel Demo Project

Backend API for a document-chat app built with FastAPI and SQLModel.

## What This Project Does

- User registration and login (JWT auth)
- Refresh token flow and logout
- Password reset via OTP email
- Document upload and PDF text extraction
- Chat sessions and streamed AI responses

## Requirements

- Python 3.14+
- `uv` (recommended) or `pip`

## 1) Setup Environment Variables

Create `.env` in the project root:

```env
DATABASE_URL=sqlite+aiosqlite:///./database.sqlite
SECRET_KEY=replace_with_a_long_random_value
GROQ_API_KEY=replace_with_your_groq_key
MAIL_HOST=sandbox.smtp.mailtrap.io
MAIL_PORT=2525
MAIL_USERNAME=replace_with_mail_username
MAIL_PASSWORD=replace_with_mail_password
MAIL_FROM=no-reply@example.com
```

## 2) Install Dependencies

Using `uv`:

```bash
uv sync
```

Using `pip`:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
```

## 3) Prepare Database

Run migrations:

```bash
alembic upgrade head
```

## 4) Start the Server

Using `uv`:

```bash
uv run fastapi dev app/app.py
```

Without `uv`:

```bash
fastapi dev app/app.py
```

Open docs at:

- `http://127.0.0.1:8000/docs`

## Quick API Flow

1. `POST /users/` to create an account
2. `POST /auth/login` to get tokens
3. Use `Authorization: Bearer <access_token>`
4. `POST /documents/` to upload a file
5. `GET /documents/` to list your files

## Project Structure

```text
app/
  api/
  core/
  models/
  repositories/
  services/
  utils/
alembic/
uploads/
```

## Security Note

- Use your own API keys.
- Keep `.env` local and out of source control.
