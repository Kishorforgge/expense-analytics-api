
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from redis.exceptions import RedisError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.expense import Expense
from app.models.category import Category
from app.models.user import User
from app.schemas.expense import ExpenseCreate, ExpenseUpdate, ExpenseResponse
from app.core.dependencies import get_current_user
from app.core.redis import get_redis


router = APIRouter(
    prefix="/expenses",
    tags=["Expenses"]
)


# INVALIDATE USER'S ANALYTICS CACHE
async def invalidate_analytics_cache(redis_client, user_id: int):
    cache_keys = [
        f"analytics:summary:user:{user_id}",
        f"analytics:category-breakdown:user:{user_id}",
        f"analytics:monthly-trends:user:{user_id}"
    ]

    try:
        await redis_client.delete(*cache_keys)
    except RedisError:
        pass

# CREATE EXPENSE
@router.post(
    "/",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_expense(
    expense_data: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    result = await db.execute(
        select(Category).where(
            Category.id == expense_data.category_id,
            Category.user_id == current_user.id
        )
    )

    category = result.scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    new_expense = Expense(
        user_id=current_user.id,
        category_id=expense_data.category_id,
        amount=expense_data.amount,
        description=expense_data.description,
        expense_date=expense_data.expense_date
    )

    db.add(new_expense)
    await db.commit()
    await db.refresh(new_expense)

    await invalidate_analytics_cache(redis_client, current_user.id)

    return new_expense


# GET ALL EXPENSES
@router.get("/", response_model=list[ExpenseResponse])
async def get_expenses(
    category_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if skip < 0 or limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="Invalid pagination parameters"
        )

    if start_date and end_date and start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="start_date cannot be after end_date"
        )

    query = select(Expense).where(
        Expense.user_id == current_user.id
    )

    if category_id is not None:
        query = query.where(
            Expense.category_id == category_id
        )

    if start_date is not None:
        query = query.where(
            Expense.expense_date >= start_date
        )

    if end_date is not None:
        query = query.where(
            Expense.expense_date <= end_date
        )

    query = query.order_by(
        Expense.expense_date.desc()
    ).offset(skip).limit(limit)

    result = await db.execute(query)

    return result.scalars().all()


# GET SINGLE EXPENSE
@router.get("/{expense_id}", response_model=ExpenseResponse)
async def get_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.user_id == current_user.id
        )
    )

    expense = result.scalar_one_or_none()

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return expense


# UPDATE EXPENSE
@router.patch(
    "/{expense_id}",
    response_model=ExpenseResponse
)
async def update_expense(
    expense_id: int,
    expense_data: ExpenseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.user_id == current_user.id
        )
    )

    expense = result.scalar_one_or_none()

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    update_data = expense_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=422,
            detail="Fields cannot be null"
        )

    if "category_id" in update_data:
        category_result = await db.execute(
            select(Category).where(
                Category.id == update_data["category_id"],
                Category.user_id == current_user.id
            )
        )

        category = category_result.scalar_one_or_none()

        if category is None:
            raise HTTPException(
                status_code=404,
                detail="Category not found"
            )

    for field, value in update_data.items():
        setattr(expense, field, value)

    await db.commit()
    await db.refresh(expense)

    await invalidate_analytics_cache(redis_client, current_user.id)

    return expense


# DELETE EXPENSE
@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_expense(
    expense_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    redis_client=Depends(get_redis)
):
    result = await db.execute(
        select(Expense).where(
            Expense.id == expense_id,
            Expense.user_id == current_user.id
        )
    )

    expense = result.scalar_one_or_none()

    if expense is None:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    await db.delete(expense)
    await db.commit()

    await invalidate_analytics_cache(redis_client, current_user.id)

    return None
