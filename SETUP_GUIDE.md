# EmberBuild Back Office - Complete Setup & API Guide

A production-ready **modular monolith** backend system for EmberBuild business operations.

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -e .

# 2. Configure environment
cp .env.example .env
# Edit .env with your database credentials and SECRET_KEY

# 3. Run migrations
alembic upgrade head

# 4. Start the server
uvicorn app.main:app --reload
```

Access the API at http://localhost:8000/docs

Default superuser: `admin@emberbuild.local` / password from `.env`

## ✨ Key Features Implemented

- ✅ **JWT Authentication** with bcrypt password hashing
- ✅ **Role-Based Access Control** (Admin, Ops, Estimator, Finance, Viewer)
- ✅ **Complete CRUD APIs** for all core resources
- ✅ **Nested Resources** (Quote line items, Job costs)
- ✅ **PDF Generation** from Jinja2 templates
- ✅ **Document Management** with file storage
- ✅ **Dashboard API** with metrics and alerts
- ✅ **Quote Intake** endpoint for field submissions
- ✅ **Alembic Migrations** for database versioning
- ✅ **Structured Logging** with error tracking
- ✅ **Global Error Handling**

## 📦 Installation

See the main [README.md](./docs/ORIGINAL_README.md) for detailed installation instructions.

## 🔐 Authentication Flow

### 1. Login
```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "email": "admin@emberbuild.local",
  "password": "your-password"
}
```

Response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### 2. Use Access Token
```http
GET /api/v1/users
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

## 🎭 Role-Based Access Control

### Role Matrix

| Resource | Admin | Ops | Estimator | Finance | Viewer |
|----------|-------|-----|-----------|---------|--------|
| Users | ✅ | ❌ | ❌ | ❌ | ❌ |
| Clients | ✅ | ✅ | ✅ | ❌ | 👁️ |
| Leads | ✅ | ❌ | ✅ | ❌ | 👁️ |
| Quotes | ✅ | ❌ | ✅ | 👁️ | 👁️ |
| Jobs | ✅ | ✅ | ❌ | 👁️ | 👁️ |
| Job Costs | ✅ | ✅ | ❌ | ✅ | 👁️ |
| Expenses | ✅ | ❌ | ❌ | ✅ | ❌ |
| Templates | ✅ | ❌ | ❌ | ❌ | ❌ |

✅ = Full access | 👁️ = Read only | ❌ = No access

## 📚 API Endpoints

### Authentication
- `POST /api/v1/auth/login` - Login and get JWT tokens

### Core Resources (CRUD)
- `/api/v1/users` - User management (Admin only)
- `/api/v1/clients` - Client management
- `/api/v1/leads` - Lead tracking
- `/api/v1/quotes` - Quote management
- `/api/v1/jobs` - Job scheduling

### Nested Resources
- `POST /api/v1/quotes/{id}/items` - Add line item to quote
- `GET /api/v1/quotes/{id}/items` - List quote line items
- `PUT /api/v1/quotes/{id}/items/{item_id}` - Update line item
- `DELETE /api/v1/quotes/{id}/items/{item_id}` - Delete line item

- `POST /api/v1/jobs/{id}/costs` - Add cost to job
- `GET /api/v1/jobs/{id}/costs` - List job costs
- `PUT /api/v1/jobs/{id}/costs/{cost_id}` - Update job cost
- `DELETE /api/v1/jobs/{id}/costs/{cost_id}` - Delete job cost

### Templates & Documents
- `GET /api/v1/templates` - List templates
- `POST /api/v1/templates` - Create template (Admin only)
- `POST /api/v1/quotes/{id}/generate_pdf` - Generate quote PDF
- `GET /api/v1/documents/{id}/download` - Download document

### Dashboard
- `GET /api/v1/dashboard/pipeline` - Lead & quote metrics
- `GET /api/v1/dashboard/jobs` - Job status metrics
- `GET /api/v1/dashboard/finance/summary` - Financial overview
- `GET /api/v1/dashboard/alerts` - System alerts

### Quote Intake
```http
POST /api/v1/quotes/intake
{
  "client_name": "John Doe",
  "client_phone": "555-1234",
  "site_address": "123 Main St",
  "line_items": [...]
}
```

## 🗄️ Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View current version
alembic current
```

## 📄 PDF Template System

Templates use Jinja2. Available variables for quote PDFs:

```jinja2
{{ quote_number }}
{{ quote.created_at }}
{{ subtotal }}, {{ tax }}, {{ total }}
{{ valid_until }}
{{ client_message }}
{% for item in quote.line_items %}
  {{ item.description }}
  {{ item.quantity }}
  {{ item.unit_price }}
{% endfor %}
```

See `templates/quote_template_v1.html` for full example.

## 📊 Dashboard Metrics

### Pipeline Endpoint
Returns counts by status:
- Leads: new, contacted, quoted, won, lost
- Quotes: draft, internal_review, sent, accepted, rejected

### Finance Summary
- Total job costs
- Expected revenue from accepted quotes
- Expenses this month
- Accepted quotes this month
- Projected profit

### Alerts
- Quotes expiring within 7 days
- Jobs missing scheduled dates
- Stale leads (>7 days old, status=new)

## 🔧 Configuration

Required environment variables in `.env`:

```env
# Database
DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/emberbuild_backoffice

# Security
SECRET_KEY=generate-with-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080  # 7 days

# First Admin User
FIRST_SUPERUSER_EMAIL=admin@emberbuild.local
FIRST_SUPERUSER_PASSWORD=change-me-in-production

# App
ENVIRONMENT=dev
DEBUG=true
```

## 🏗️ Project Structure

```
emberbuild-backoffice/
├── alembic/              # Database migrations
├── app/
│   ├── api/v1/          # API routes
│   ├── core/            # Config, DB, Security, RBAC
│   ├── models/          # SQLModel models (12 tables)
│   ├── schemas/         # Pydantic schemas
│   ├── services/        # Business logic (PDF, etc.)
│   └── main.py          # FastAPI app
├── storage/documents/   # Generated PDFs
├── templates/           # Jinja2 templates
└── alembic.ini         # Alembic config
```

## 🧪 Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=app

# Specific test file
pytest tests/test_auth.py
```

## 🚀 Deployment

### Using Docker (recommended)

```bash
docker build -t emberbuild-backoffice .
docker run -p 8000:8000 --env-file .env emberbuild-backoffice
```

### Manual Deployment

```bash
# Install dependencies
pip install -e .

# Run migrations
alembic upgrade head

# Start with gunicorn
gunicorn app.main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 🔒 Security Checklist

- [ ] Generate SECRET_KEY with `openssl rand -hex 32`
- [ ] Change FIRST_SUPERUSER_PASSWORD
- [ ] Use HTTPS in production
- [ ] Set DEBUG=false in production
- [ ] Secure DATABASE_URL credentials
- [ ] Configure CORS origins
- [ ] Enable rate limiting (optional)
- [ ] Set up log monitoring

## 📖 API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🐛 Troubleshooting

### "Could not validate credentials"
- Token may be expired (30 min default)
- Check SECRET_KEY matches between sessions
- Verify Authorization header format

### Database connection errors
- Ensure PostgreSQL is running
- Check DATABASE_URL format
- Verify database exists

### Migration conflicts
- Run `alembic upgrade head`
- Check all models imported in `app/core/db.py`

## 📝 License

Proprietary - EmberBuild
