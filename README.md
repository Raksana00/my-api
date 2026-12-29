# My API: Earthquakes

A REST and GraphQL API for earthquake data, built with FastAPI. Reading data is public; changing it requires a registered, logged-in user.

## Links

- **Live API:** https://my-api-u4c9.onrender.com
- **Swagger UI:** https://my-api-u4c9.onrender.com/docs
- **Postman documentation:** [My API - Earthquakes](https://www.postman.com/rksanismayilova2-9721774/my-api/collection/h3nvxrk/my-api-earthquakes?action=share&creator=61085014)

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
| `DATABASE_URL` | Database connection string, defaults to local SQLite | In production |
| `REDIS_URL` | Redis connection string | In production |
| `SECRET_KEY` | Key used to sign tokens | In production |

### Running Locally

Load the data and start the server:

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
| POST | `/earthquakes` | Create an earthquake | Logged in |
| PUT | `/earthquakes/{id}` | Replace an earthquake | Logged in |
| PATCH | `/earthquakes/{id}` | Update selected fields | Logged in |
| DELETE | `/earthquakes/{id}` | Delete an earthquake | Logged in |
| POST | `/auth/register` | Register a user | Public |
| POST | `/auth/token` | Obtain an access token | Public |
| POST | `/graphql` | Run a GraphQL query | Public |
| GET | `/health` | Check service and cache status | Public |

The list endpoint accepts `page`, `limit` (1 to 20) and `min_magnitude`.

Protected endpoints require the header `Authorization: Bearer <token>`.

## Deployment

The application runs on Render as a web service.

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- **Environment variables:** `DATABASE_URL`, `REDIS_URL`, `SECRET_KEY`

Run `python seed.py` once with the production `DATABASE_URL` to load the data.

## Data Source

[USGS Earthquake Catalog](https://earthquake.usgs.gov/fdsnws/event/1/): up to 2,000 events of magnitude 5.0 or higher since 2015.