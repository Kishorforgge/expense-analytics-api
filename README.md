**Live Demo:** https://expense-analytics-api.onrender.com/docs
# Expense Analytics API

A backend REST API for managing personal expenses, tracking spending patterns, and generating financial insights. Built with **FastAPI, PostgreSQL, Redis, Docker, and Google Gemini AI**.

The project combines traditional backend engineering with practical Generative AI features, including natural-language expense extraction.

## Key Features

### Authentication & User Management
- User registration and login
- JWT-based authentication
- Secure password hashing
- User-specific data access and authorization

### Expense Management
- Create, retrieve, update, and delete expenses
- Categorize expenses
- Filter expenses and paginate results
- Validate expense amounts and category ownership

### Analytics & Insights
- Total spending summary
- Category-wise expense breakdown
- Monthly spending trends
- Redis caching for faster analytics responses
- Cache invalidation when expense records change

### Generative AI Integration
- Integrated Google Gemini API
- Convert natural-language expense descriptions into structured data
- Extract expense amount, category, description, and date
- Validate AI-generated results using Pydantic
- Preview extracted expense details before saving
- Handle invalid AI responses and temporary service failures

**Example:**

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
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12+
- PostgreSQL
- Redis
- uv
- Docker Desktop (optional)
- Google Gemini API key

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

Replace the example values with your local database credentials and API key.

**Security:** Never commit your `.env` file or expose API keys in source code.

### 4. Run database migrations

```bash
uv run alembic upgrade head
```

Ensure PostgreSQL and Redis are running before starting the application.

### 5. Start the application

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### 6. Explore the API

FastAPI interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative API documentation:

```text
http://127.0.0.1:8000/redoc
```

## Running with Docker

You can also run the application using Docker Compose.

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

## API Endpoints

| Module | Endpoint | Method |
|---|---|---|
| Authentication | `/auth/register` | POST |
| Authentication | `/auth/login` | POST |
| Authentication | `/auth/me` | GET |
| Categories | `/categories/` | POST |
| Categories | `/categories/` | GET |
| Expenses | `/expenses/` | POST |
| Expenses | `/expenses/` | GET |
| Expenses | `/expenses/{expense_id}` | GET |
| Expenses | `/expenses/{expense_id}` | PATCH |
| Expenses | `/expenses/{expense_id}` | DELETE |
| Analytics | `/analytics/summary` | GET |
| Analytics | `/analytics/category-breakdown` | GET |
| Analytics | `/analytics/monthly-trends` | GET |
| AI Features | `/ai/expenses/preview` | POST |

Protected endpoints require a valid JWT access token.

## Running Tests

Run the automated test suite:

```bash
uv run pytest
```

Run a specific test module:

```bash
uv run pytest tests/test_analytics.py -v
```

## Future Improvements

- Deploy the API to a cloud platform
- Add automated AI endpoint tests
- Add AI-powered spending summaries
- Improve monitoring and logging
- Add CI/CD using GitHub Actions

## Author

**Kishor G**

Computer Science & Engineering

GitHub: [@Kishorforgge](https://github.com/Kishorforgge)

---

If you find this project interesting, feel free to explore the repository and its implementation.
