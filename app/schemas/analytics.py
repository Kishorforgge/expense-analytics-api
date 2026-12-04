from decimal import Decimal
from pydantic import BaseModel


class AnalyticsSummary(BaseModel):
    total_expenses: int
    total_spent: Decimal
    average_expense: Decimal
    highest_expense: Decimal

class CategoryBreakdown(BaseModel):
    category: str
    total_spent: Decimal
    transaction_count: int
    average_spent: Decimal

class MonthlyTrend(BaseModel):
    year: int
    month: int
    total_spent: Decimal
    transaction_count: int