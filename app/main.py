from fastapi import FastAPI
from app.routers.categories import router as categories_router
from app.routers.expenses import router as expenses_router
from app.routers.auth import router as auth_router
from app.routers.analytics import router as analytics_router
from app.routers import ai
from fastapi.responses import RedirectResponse

app = FastAPI(title="Expense Analytics API")
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs", status_code=302)

app.include_router(ai.router)
app.include_router(auth_router)
app.include_router(analytics_router)
app.include_router(categories_router)
app.include_router(expenses_router)

@app.get("/health")
async def health_check():
    return {"status": "healthy"}