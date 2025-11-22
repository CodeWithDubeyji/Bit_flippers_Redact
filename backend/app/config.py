from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/chainguard"
    
    # Redis (for future caching)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API Settings
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "ChainGuard"
    VERSION: str = "1.0.0"
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:3000"]
    
    # Model Settings
    MODEL_PATH: str = "./models"
    ACTIVE_MODEL: str = "xgboost_v2.1.pkl"
    
    class Config:
        env_file = ".env"

settings = Settings()