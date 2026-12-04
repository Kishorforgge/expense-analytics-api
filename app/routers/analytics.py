
import json
from decimal import Decimal

from fastapi import APIRouter, Depends
from redis.exceptions import RedisError
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.core.dependencies import get_current_user
from app.core.redis import get_redis
from app.models.user import User
from app.models.expense import Expense
from app.models.category import Category
from app.schemas.analytics import (
    AnalyticsSummary,
    CategoryBreakdown,
    MonthlyTrend,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


async def get_cached_data(redis_client, cache_key: str):
    try:
        cached_data = await redis_client.get(cache_key)

        if cached_data:
            return json.loads(cached_data)

    except (RedisError, json.JSONDecodeError):
        pass

    return None


async def set_cached_data(redis_client, cache_key: str, data):
    try:
        await redis_client.set(
            cache_key,
            json.dumps(data, default=str),
            ex=300
        )
    except RedisError:
        pass


@router.get("/summary", response_model=AnalyticsSummary)
async def get_expense_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    cache_key = f"analytics:summary:user:{current_user.id}"

    cached_data = await get_cached_data(redis_client, cache_key)

    if cached_data is not None:
        return cached_data

    query = select(
        func.count(Expense.id),
        func.coalesce(func.sum(Expense.amount), Decimal("0")),
        func.coalesce(func.avg(Expense.amount), Decimal("0")),
        func.coalesce(func.max(Expense.amount), Decimal("0"))
    ).where(
        Expense.user_id == current_user.id
    )

    result = await db.execute(query)

    total_expenses, total_spent, average_expense, highest_expense = result.one()

    summary = {
        "total_expenses": total_expenses,
        "total_spent": total_spent,
        "average_expense": average_expense,
        "highest_expense": highest_expense
    }

    await set_cached_data(redis_client, cache_key, summary)

    return summary


@router.get(
    "/category-breakdown",
    response_model=list[CategoryBreakdown]
)
async def get_category_breakdown(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    cache_key = f"analytics:category-breakdown:user:{current_user.id}"

    cached_data = await get_cached_data(redis_client, cache_key)

    if cached_data is not None:
        return cached_data

    query = (
        select(
            Category.name.label("category"),
            func.sum(Expense.amount).label("total_spent"),
            func.count(Expense.id).label("transaction_count"),
            func.avg(Expense.amount).label("average_spent")
        )
        .join(Expense, Expense.category_id == Category.id)
        .where(
            Expense.user_id == current_user.id,
            Category.user_id == current_user.id
        )
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Expense.amount).desc())
    )

    result = await db.execute(query)

    breakdown = [
        {
            "category": row.category,
            "total_spent": row.total_spent,
            "transaction_count": row.transaction_count,
            "average_spent": row.average_spent
        }
        for row in result.all()
    ]

    await set_cached_data(redis_client, cache_key, breakdown)

    return breakdown


@router.get("/monthly-trends", response_model=list[MonthlyTrend])
async def get_monthly_trends(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    cache_key = f"analytics:monthly-trends:user:{current_user.id}"

    cached_data = await get_cached_data(redis_client, cache_key)

    if cached_data is not None:
        return cached_data

    year = func.extract("year", Expense.expense_date)
    month = func.extract("month", Expense.expense_date)

    query = (
        select(
            year.label("year"),
            month.label("month"),
            func.sum(Expense.amount).label("total_spent"),
            func.count(Expense.id).label("transaction_count")
        )
        .where(Expense.user_id == current_user.id)
        .group_by(year, month)
        .order_by(year, month)
    )

    result = await db.execute(query)

    trends = [
        {
            "year": int(row.year),
            "month": int(row.month),
            "total_spent": row.total_spent,
            "transaction_count": row.transaction_count
        }
        for row in result.all()
    ]

    await set_cached_data(redis_client, cache_key, trends)

    return trends

