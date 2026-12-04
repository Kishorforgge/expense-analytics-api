from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    category_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str = Field(min_length=2, max_length=255)
    expense_date: date


class ExpenseUpdate(BaseModel):
    category_id: int | None = None
    amount: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=12,
        decimal_places=2
    )
    description: str | None = Field(
        default=None,
        min_length=2,
        max_length=255
    )
    expense_date: date | None = None


class ExpenseResponse(BaseModel):
    id: int
    category_id: int
    amount: Decimal
    description: str
    expense_date: date

    model_config = ConfigDict(from_attributes=True)