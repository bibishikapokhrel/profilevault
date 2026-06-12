# ProfileVault

A full-stack web application for secure user authentication, profile management, and private document storage. Users can register, manage their profile, upload a profile photo, and store private documents with presigned S3 URLs.

## Tech Stack

**Backend:** FastAPI, SQLAlchemy, Alembic, PostgreSQL, Boto3 (S3), python-jose (JWT), bcrypt, Uvicorn

**Frontend:** React 18, React Router, Vite

**Infrastructure:** Docker Compose, Floci (local S3-compatible storage), PgAdmin

---

## Prerequisites

- Python >= 3.14
- [uv](https://docs.astral.sh/uv/) (package manager)
- Node.js >= 18
- Docker and Docker Compose

---

## Getting Started

### 1. Clone the repository

```bash
git clone <repo-url>
cd profilevault
```

### 2. Configure environment variables

Copy the example below into a `.env` file at the project root:

```env
DATABASE_URL=postgresql+psycopg://appuser:apppass@localhost:5432/profilevault
JWT_SECRET=your-secret-key-here

S3_ENDPOINT=http://localhost:4900
S3_ACCESS_KEY=your-access-key
S3_SECRET_KEY=your-secret-key
S3_BUCKET=profilevault
S3_REGION=us-east-1
```

Configure the frontend API URL in `frontend/.env`:

```env
VITE_API_URL=http://localhost:8000
```

### 3. Start infrastructure services

```bash
docker compose up -d
```

This starts:
- **PostgreSQL** on `localhost:5432`
- **Floci** (S3-compatible storage) on `localhost:4900`
- **PgAdmin** on `localhost:4500`

### 4. Install backend dependencies and run migrations

```bash
uv sync
uv run alembic upgrade head
```

### 5. Start the backend server

```bash
uv run uvicorn app.main:app --reload
```

API is available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

### 6. Install frontend dependencies and start dev server

```bash
cd frontend
npm install
npm run dev
```

Frontend is available at `http://localhost:5173`.

---

## API Reference

| Endpoint | Method | Auth | Description |
|---|---|---|---|
| `/auth/signup` | POST | No | Register a new user |
| `/auth/signin` | POST | No | Sign in and receive a JWT |
| `/users/me` | GET | Yes | Get current user profile |
| `/users/me` | PATCH | Yes | Update display name |
| `/upload/photo` | POST | Yes | Upload profile photo |
| `/upload/document/url` | POST | Yes | Get presigned URL for document upload |
| `/upload/document/confirm` | POST | Yes | Confirm document was uploaded |
| `/upload/documents` | GET | Yes | List all documents for current user |
| `/upload/document/{id}/url` | GET | Yes | Get presigned download URL |
| `/upload/document/{id}` | DELETE | Yes | Delete a document |

Protected endpoints require a `Bearer <token>` header.

### Document upload flow

Documents are uploaded directly to S3 from the client using a presigned URL:

1. `POST /upload/document/url` — backend generates a presigned PUT URL (90-second expiry)
2. Client `PUT`s the file directly to the returned URL
3. `POST /upload/document/confirm` — backend saves the document record to the database

---

## Project Structure

```
profilevault/
├── app/
│   ├── main.py                  # FastAPI app, CORS, lifespan
│   ├── s3.py                    # S3 client, presigned URL helpers
│   ├── auth/
│   │   └── auth.py              # JWT creation/validation, password hashing
│   ├── dependencies/
│   │   └── dependency.py        # get_current_user FastAPI dependency
│   ├── models/
│   │   ├── base.py              # SQLAlchemy engine and session
│   │   └── models.py            # User and Document ORM models
│   ├── schemas/
│   │   └── schemas.py           # Pydantic request/response schemas
│   └── routers/
│       ├── auth.py              # /auth endpoints
│       ├── user.py              # /users endpoints
│       └── upload.py            # /upload endpoints
├── alembic/                     # Database migrations
├── frontend/
│   ├── src/
│   │   ├── main.jsx             # React entry point
│   │   ├── App.jsx              # Route definitions
│   │   ├── api.js               # Fetch wrapper with JWT injection
│   │   ├── auth.js              # localStorage token helpers
│   │   ├── pages/
│   │   │   ├── Signup.jsx
│   │   │   ├── Signin.jsx
│   │   │   └── Dashboard.jsx    # Profile management and document vault
│   │   └── components/
│   │       └── ProtectedRoute.jsx
│   └── vite.config.js
├── docker-compose.yaml
├── pyproject.toml
└── .env
```

---

## Database Migrations

```bash
# Create a new migration
uv run alembic revision --autogenerate -m "description"

# Apply all pending migrations
uv run alembic upgrade head

# Rollback one migration
uv run alembic downgrade -1
```

---

## Notes

- JWT tokens expire after **5 days**
- Presigned S3 URLs (upload and download) expire after **90 seconds**
- Profile photos are stored publicly; documents are private and only accessible via presigned URLs
- CORS is configured for `http://localhost:5173` only — update `app/main.py` for production domains
