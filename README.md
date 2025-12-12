# EmberBuild Back Office

A production-ready **modular monolith** backend system for EmberBuild business operations, built with FastAPI, SQLModel, and PostgreSQL.

## Features

- **Users & Roles**: Authentication and role-based access control
- **Clients & Sites**: Client and site location management
- **Leads**: Lead tracking and source attribution
- **Quotes**: Quote generation with line items and status tracking
- **Jobs**: Job scheduling, tracking, and cost management
- **Templates**: Document template management
- **Expenses & Budgets**: Financial tracking and budgeting
- **Campaigns**: Marketing campaign and lead source tracking

## Tech Stack

- **Python 3.11+**
- **FastAPI**: Modern, fast web framework
- **SQLModel**: SQL databases using Python type annotations
- **PostgreSQL**: Production database
- **Uvicorn**: ASGI server
- **Pydantic Settings**: Configuration management

## Prerequisites

- Python 3.11 or higher
- PostgreSQL database
- pip or uv for package management

## Installation

### Using pip + venv

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Unix/macOS:
source venv/bin/activate

# Install dependencies
pip install -e .
```

### Using uv (recommended)

```bash
# Install uv if you haven't already
pip install uv

# Create virtual environment and install dependencies
uv venv
uv pip install -e .
```

## Configuration

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Update the `.env` file with your database credentials:
   ```
   DATABASE_URL=postgresql+psycopg2://your_user:your_password@localhost:5432/emberbuild_backoffice
   ```

3. Create the database:
   ```sql
   CREATE DATABASE emberbuild_backoffice;
   ```

## Running the Application

### Development Server

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Interactive docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc
- Health check: http://localhost:8000/health

### Production Server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Project Structure

```
emberbuild-backoffice/
├── app/
│   ├── api/
│   │   ├── deps.py           # Dependencies
│   │   └── v1/
│   │       ├── router.py     # Main v1 router
│   │       ├── users.py      # User endpoints
│   │       ├── clients.py    # Client endpoints
│   │       ├── leads.py      # Lead endpoints
│   │       ├── quotes.py     # Quote endpoints
│   │       └── jobs.py       # Job endpoints
│   ├── core/
│   │   ├── config.py         # Configuration
│   │   └── db.py             # Database setup
│   ├── models/               # SQLModel database models
│   ├── schemas/              # Pydantic schemas for API
│   └── main.py               # FastAPI application
├── .env.example
├── pyproject.toml
└── README.md
```

## API Endpoints

### Core Resources

- **Users**: `/api/v1/users`
- **Clients**: `/api/v1/clients`
- **Leads**: `/api/v1/leads`
- **Quotes**: `/api/v1/quotes`
- **Jobs**: `/api/v1/jobs`

Each resource supports standard CRUD operations:
- `POST /` - Create
- `GET /` - List all
- `GET /{id}` - Get by ID
- `PUT /{id}` - Update
- `DELETE /{id}` - Delete

## Development

### Database Migrations

On startup, the application will automatically create all tables. For production, consider using Alembic for migrations.

### Authentication

Basic authentication scaffolding is included. Extend `app/api/deps.py` to implement your authentication logic.

## License

Proprietary - EmberBuild
