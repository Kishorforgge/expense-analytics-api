from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.category import Category
from app.models.expense import Expense
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)


# CREATE CATEGORY
@router.post(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_category(
    category_data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Category).where(
            Category.name == category_data.name,
            Category.user_id == current_user.id
        )
    )

    existing_category = result.scalar_one_or_none()

    if existing_category:
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    new_category = Category(
        name=category_data.name,
        user_id=current_user.id
    )

    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)

    return new_category


# GET ALL CATEGORIES
@router.get("/", response_model=list[CategoryResponse])
async def get_categories(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Category).where(
            Category.user_id == current_user.id
        )
    )

    return result.scalars().all()


# UPDATE CATEGORY
@router.put(
    "/{category_id}",
    response_model=CategoryResponse
)
async def update_category(
    category_id: int,
    category_data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    )

    category = result.scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    duplicate_result = await db.execute(
        select(Category).where(
            Category.name == category_data.name,
            Category.user_id == current_user.id,
            Category.id != category_id
        )
    )

    if duplicate_result.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    category.name = category_data.name

    await db.commit()
    await db.refresh(category)

    return category


# DELETE CATEGORY
@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(
        select(Category).where(
            Category.id == category_id,
            Category.user_id == current_user.id
        )
    )

    category = result.scalar_one_or_none()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    expense_result = await db.execute(
        select(Expense.id).where(
            Expense.category_id == category_id
        ).limit(1)
    )

    if expense_result.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete a category that has existing expenses"
        )

    await db.delete(category)
    await db.commit()

    return None