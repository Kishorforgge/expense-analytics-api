
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class AIExpenseRequest(BaseModel):
    text: str = Field(
        min_length=3,
        max_length=500,
        description="Natural language expense description"
    )


class AIExpensePreview(BaseModel):
    amount: Decimal
    category: str
    description: str
    expense_date: date
    message: str

class AIExpenseExtraction(BaseModel):
    amount: Decimal
    category: str
    description: str
    expense_date: date

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value):
        if value <= 0:
            raise ValueError("Amount must be greater than zero")
        return value
