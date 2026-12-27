# My API: Earthquakes

A REST and GraphQL API for earthquake data, built with FastAPI. Reading data is public; changing it requires an administrator account.

## Links

- **Live API:** `LIVE_URL`
- **Swagger UI:** `LIVE_URL/docs`
- **Postman documentation:** `POSTMAN_URL`

## Features

- Create, read, update and delete earthquake records
- OAuth2 password flow with JWT bearer tokens
- Pagination with a maximum of 20 items per page
- Redis caching, with an in-memory fallback for local development
- GraphQL endpoint for read queries

## Tech Stack

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL (SQLite locally), Redis, Strawberry GraphQL, Google Cloud Run.

## Getting Started

### Installation

```bash
git clone https://github.com/Raksana00/my-api.git
cd my-api
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS and Linux
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Configuration

| Variable | Description | Required |
|---|---|---|
| `ADMIN_PASSWORD` | Administrator password, at least 8 characters | For seeding |
| `ADMIN_USERNAME` | Administrator username, defaults to `admin` | No |
| `DATABASE_URL` | Database connection string, defaults to local SQLite | In production |
| `REDIS_URL` | Redis connection string | In production |
| `SECRET_KEY` | Key used to sign tokens | In production |

### Running Locally

Set `ADMIN_PASSWORD`, then load the data and start the server:

```bash
# Windows PowerShell
$env:ADMIN_PASSWORD="your-password"

# macOS and Linux
export ADMIN_PASSWORD="your-password"
```

```bash
python seed.py
uvicorn app.main:app --reload
```

Swagger UI is available at http://localhost:8000/docs.

### Tests

```bash
pytest
```

## API Reference

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/earthquakes` | List earthquakes | Public |
| GET | `/earthquakes/{id}` | Get one earthquake | Public |
| POST | `/earthquakes` | Create an earthquake | Admin |
| PUT | `/earthquakes/{id}` | Replace an earthquake | Admin |
| PATCH | `/earthquakes/{id}` | Update selected fields | Admin |
| DELETE | `/earthquakes/{id}` | Delete an earthquake | Admin |
| POST | `/auth/register` | Register a user | Public |
| POST | `/auth/token` | Obtain an access token | Public |
| POST | `/graphql` | Run a GraphQL query | Public |
| GET | `/health` | Check service and cache status | Public |

The list endpoint accepts `page`, `limit` (1 to 20) and `min_magnitude`.

Protected endpoints require the header `Authorization: Bearer <token>`.

## Deployment

The application runs on Google Cloud Run, with PostgreSQL hosted on Neon and Redis on Upstash.

1. Copy `env.example.yaml` to `env.yaml` and fill in the values.
2. Run `seed.py` once with the production variables and `ADMIN_PASSWORD` set.
3. Deploy the service:

```bash
gcloud run deploy my-api --source . --region us-central1 \
  --allow-unauthenticated --max-instances 1 --env-vars-file env.yaml
```

## Data Source

[USGS Earthquake Catalog](https://earthquake.usgs.gov/fdsnws/event/1/): up to 2,000 events of magnitude 5.0 or higher since 2015.