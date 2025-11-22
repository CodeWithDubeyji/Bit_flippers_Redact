
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.transactions import router as transactions_router
from app.api.v1.analytics import router as analytics_router
from app.core.ml.model_loader import ModelLoader

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(
    dashboard_router,
    prefix=settings.API_V1_PREFIX,
    tags=["dashboard"]
)

app.include_router(
    transactions_router,
    prefix=settings.API_V1_PREFIX,
    tags=["transactions"]
)

app.include_router(
    analytics_router,
    prefix=settings.API_V1_PREFIX,
    tags=["analytics"]
)

@app.on_event("startup")
async def startup_event():
    """Load ML models on startup"""
    model_loader = ModelLoader()
    await model_loader.load_models()
    app.state.model_loader = model_loader

@app.get("/")
def read_root():
    return {"Hello": "World"}