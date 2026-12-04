from fastapi import APIRouter, Depends, HTTPException
from google.genai.errors import APIError

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.ai_expense import AIExpenseRequest, AIExpensePreview
from app.services.gemini import extract_expense
from pydantic import ValidationError
router = APIRouter(prefix="/ai", tags=["AI Features"])
import logging

logger = logging.getLogger(__name__)

@router.post("/expenses/preview", response_model=AIExpensePreview)
async def preview_expense(
    request: AIExpenseRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        extracted = await extract_expense(request.text)

        return AIExpensePreview(
            amount=extracted.amount,
            category=extracted.category,
            description=extracted.description,
            expense_date=extracted.expense_date,
            message="Expense details extracted successfully. Review before saving."
        )

    except APIError as exc:
        logger.error(
        "Gemini API error: code=%s, message=%s",
        exc.code,
        exc.message
    )

        if exc.code in (408, 429, 500, 502, 503, 504):
            raise HTTPException(
                status_code=503,
                detail="AI service is temporarily unavailable. Please try again later."
        ) from exc

        raise HTTPException(
            status_code=502,
            detail="Unable to process your expense with the AI service."
    ) from exc
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail="Could not extract valid expense details. Please include an amount."
        ) from exc   
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail="AI service returned an invalid or empty response."
        ) from exc