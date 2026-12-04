# Expense Analytics API

A backend REST API for managing personal expenses, tracking spending patterns, and generating financial insights. Built using **FastAPI, PostgreSQL, SQLAlchemy, Redis, Docker, and Google Gemini AI**.

This project combines backend engineering concepts with practical Generative AI integration, including natural-language expense extraction.

**Live API Documentation:** [https://expense-analytics-api.onrender.com/docs](https://expense-analytics-api.onrender.com/docs)

---

## Key Features

### 1. Authentication & User Management
- User registration and login.
- JWT-based authentication.
- Secure password hashing.
- User-specific data access and authorization.

### 2. Expense Management
- Create, retrieve, update, and delete expenses.
- Organize expenses into categories.
- Filter expenses and paginate results.
- Validate expense amounts and category ownership.
- Enforce user-level data isolation.

### 3. Analytics & Insights
- Total spending summary.
- Category-wise expense breakdown.
- Monthly spending trends.
- Redis caching for frequently requested analytics.
- Cache invalidation when expense records change.

### 4. Generative AI Integration
- Integrated Google Gemini API.
- Convert natural-language expense descriptions into structured data.
- Extract expense amount, category, description, and date.
- Validate AI-generated responses using Pydantic.
- Preview extracted expense details before saving.
- Handle invalid AI responses and API failures.

**Example**

Input:
> I spent 350 rupees on lunch today.

Extracted result:

```json
{
  "amount": "350",
  "category": "Food",
  "description": "Lunch",
  "expense_date": "2026-12-04",
  "message": "Expense details extracted successfully. Review before saving."
}
```

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API framework |
| PostgreSQL | Relational database |
| SQLAlchemy | ORM and database operations |
| Pydantic | Data validation and schemas |
| Alembic | Database migrations |
| Redis | Analytics caching |
| JWT | Authentication |
| Google Gemini API | AI-powered expense extraction |
| Docker & Docker Compose | Containerization |
| Pytest | Automated testing |
| uv | Python dependency management |

---

## Architecture Overview

```text
                  Client
                    |
                    v
              FastAPI Application
                    |
        +-----------+-----------+
        |           |           |
        v           v           v
   Authentication  Expenses  Analytics
        |           |           |
        +-----------+-----------+
                    |
                    v
               PostgreSQL
                    |
                    v
              Redis Cache

              AI Expense Preview
                    |
                    v
               Gemini API
                    |
                    v
             Pydantic Validation
                    |
                    v
             Structured Preview
```

---

## Project Structure

```text
expense-analytics-api/
│
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── redis.py
│   │   └── security.py
│   │
│   ├── database/
│   │   ├── base.py
│   │   └── session.py
│   │
│   ├── models/
│   │   ├── user.py
│   │   ├── category.py
│   │   └── expense.py
│   │
│   ├── routers/
│   │   ├── auth.py
│   │   ├── categories.py
│   │   ├── expenses.py
│   │   ├── analytics.py
│   │   └── ai.py
│   │
│   ├── schemas/
│   ├── services/
│   │   └── gemini.py
│   │
│   └── main.py
│
├── migrations/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── pyproject.toml
├── pytest.ini
├── uv.lock
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL
- Redis
- uv
- Google Gemini API key
- Docker Desktop (optional)

### 1. Clone the repository

```bash
git clone https://github.com/Kishorforgge/expense-analytics-api.git

cd expense-analytics-api
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/expense_db

TEST_DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/expense_test_db

SECRET_KEY=your_secret_key

ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=30

REDIS_URL=redis://localhost:6379/0

GEMINI_API_KEY=your_gemini_api_key
```

Replace the example values with your own local configuration.

**Security:** Never commit your `.env` file or expose API keys in source code.

### 4. Run database migrations

Ensure PostgreSQL is running, then execute:

```bash
uv run alembic upgrade head
```

Ensure Redis is also running before starting the application.

### 5. Start the application

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### 6. Explore API documentation

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

---

## Running with Docker

Build and start the services:

```bash
docker compose up --build -d
```

View application logs:

```bash
docker compose logs -f api
```

Stop the services:

```bash
docker compose down
```

Make sure the required environment variables are configured before starting the containers.

---

## API Endpoints

| Module | Endpoint | Method |
|---|---|---|
| Authentication | `/auth/register` | POST |
| Authentication | `/auth/login` | POST |
| Authentication | `/auth/me` | GET |
| Categories | `/categories/` | POST |
| Categories | `/categories/` | GET |
| Categories | `/categories/{category_id}` | PUT |
| Categories | `/categories/{category_id}` | DELETE |
| Expenses | `/expenses/` | POST |
| Expenses | `/expenses/` | GET |
| Expenses | `/expenses/{expense_id}` | GET |
| Expenses | `/expenses/{expense_id}` | PATCH |
| Expenses | `/expenses/{expense_id}` | DELETE |
| Analytics | `/analytics/summary` | GET |
| Analytics | `/analytics/category-breakdown` | GET |
| Analytics | `/analytics/monthly-trends` | GET |
| AI Features | `/ai/expenses/preview` | POST |

**Authentication:** Protected endpoints require a valid JWT access token.

Refer to Swagger UI for request schemas, parameters, and response formats.

---

## Running Tests

Run the complete automated test suite:

```bash
uv run pytest
```

Run a specific test module:

```bash
uv run pytest tests/test_analytics.py -v
```

The local test suite has passed **13 tests**.

---

## Deployment

The application is deployed on Render.

- **Live API:** [Expense Analytics API](https://expense-analytics-api.onrender.com)
- **Swagger Documentation:** [Explore API Endpoints](https://expense-analytics-api.onrender.com/docs)

**Deployment note:** The Gemini-powered endpoint currently encounters an external API location restriction in the Render environment. The AI integration has been tested locally; production availability of this feature depends on resolving the provider-side restriction. The other backend functionality is deployed separately.

---

## Future Improvements

- Add automated tests for the AI expense extraction endpoint.
- Implement AI-powered spending summaries.
- Improve application monitoring and structured logging.
- Add CI/CD automation using GitHub Actions.
- Improve production deployment reliability.

---

## Author

**Kishor G**

Computer Science & Engineering

GitHub: [@Kishorforgge](https://github.com/Kishorforgge)

---

If you find this project interesting, feel free to explore the repository and its implementation.
