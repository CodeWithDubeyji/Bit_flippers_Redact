# ChainGuard Dashboard Implementation Prompt

## Overview

You are building a DeFi fraud detection system called **ChainGuard**. Generate complete, production-ready code for the Dashboard API endpoints and supporting utilities according to the following specifications.

---

## PROJECT CONTEXT

ChainGuard is a DeFi transaction fraud detection system that:
- Accepts single transaction uploads or bulk CSV uploads
- Uses ML models (XGBoost/GNN) to predict fraud with risk scores 0-100
- Stores analysis results in PostgreSQL
- Provides analytics on historical fraud patterns

**Important:** The system does NOT have authentication, wallet integration, or real-time blockchain monitoring - it's a simple upload-and-analyze tool.

---

## FILE STRUCTURE

```
chainguard-backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── api/
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── dashboard.py          # IMPLEMENT THIS
│   ├── db/
│   │   ├── database.py               # IMPLEMENT THIS
│   │   ├── models.py
│   │   └── repositories/
│   │       └── transaction_repo.py   # IMPLEMENT THIS
│   ├── schemas/
│   │   └── response.py               # IMPLEMENT THIS
│   └── utils/
│       └── logger.py                 # IMPLEMENT THIS
```

---

## REQUIREMENTS

### 1. DATABASE MODELS (app/db/models.py)

**Already defined - DO NOT modify:**

```python
class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String, nullable=True, index=True)
    tx_hash = Column(String, index=True)
    sender_address = Column(String)
    receiver_address = Column(String)
    value = Column(Float)
    gas_used = Column(Integer)
    gas_price = Column(Float)
    block_number = Column(Integer, nullable=True)
    risk_score = Column(Float, index=True)
    prediction = Column(String)  # 'normal' or 'fraudulent'
    confidence = Column(Float)
    alert_message = Column(Text)
    features = Column(JSON)
    top_features = Column(JSON)
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
```

---

### 2. IMPLEMENT: app/db/repositories/transaction_repo.py

Create a repository class with these async methods:

```python
class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db
    
    # Dashboard Statistics
    async def count_total() -> int
        # Count all transactions in database
    
    async def count_fraudulent() -> int
        # Count transactions where prediction == 'fraudulent'
    
    async def get_average_risk_score() -> float
        # Calculate average of all risk_score values
    
    async def get_top_risky(limit: int = 10) -> List[Transaction]
        # Get top N transactions ordered by risk_score DESC
        # Return: id, tx_hash, risk_score, prediction, analyzed_at, sender_address
    
    async def get_recent_all(limit: int = 50) -> List[Transaction]
        # Get recent transactions ordered by analyzed_at DESC
    
    async def get_recent_fraudulent(limit: int = 50) -> List[Transaction]
        # Get recent fraudulent transactions only
    
    async def get_recent_normal(limit: int = 50) -> List[Transaction]
        # Get recent normal transactions only
```

**Requirements:**
- Use SQLAlchemy ORM queries
- Handle empty database gracefully (return 0, empty lists, etc.)
- Add proper error handling with try-except
- Use type hints
- Add docstrings to each method

---

### 3. IMPLEMENT: app/schemas/response.py

Create Pydantic response models:

```python
# Dashboard Statistics Response
class DashboardStats(BaseModel):
    total_scans: int
    fraud_found: int
    fraud_percentage: float
    avg_risk_score: float

# Recent Transaction Response
class RecentTransaction(BaseModel):
    id: int
    tx_hash: str
    sender_address: str
    receiver_address: str
    value: float
    risk_score: float
    prediction: str
    analyzed_at: datetime
    
    class Config:
        from_attributes = True

# Top Risky Transaction Response
class RiskyTransaction(BaseModel):
    id: int
    tx_hash: str
    risk_score: float
    prediction: str
    alert_message: str
    analyzed_at: datetime
    
    class Config:
        from_attributes = True
```

---

### 4. IMPLEMENT: app/api/v1/dashboard.py

Create FastAPI router with these endpoints:

```python
router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Get quick statistics for dashboard:
    - Total transactions analyzed
    - Number of fraudulent transactions
    - Fraud percentage
    - Average risk score
    
    Returns:
        DashboardStats with current statistics
    """
    # Use TransactionRepository to fetch data
    # Calculate fraud_percentage = (fraud_found / total_scans * 100) if total > 0 else 0
    # Round avg_risk_score to 2 decimal places

@router.get("/top-risky", response_model=List[RiskyTransaction])
async def get_top_risky_transactions(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get top N riskiest transactions ordered by risk score.
    
    Args:
        limit: Number of transactions to return (1-50, default 10)
    
    Returns:
        List of top risky transactions
    """
    # Use repository.get_top_risky(limit)

@router.get("/recent", response_model=List[RecentTransaction])
async def get_recent_transactions(
    limit: int = Query(50, ge=1, le=100),
    filter_type: str = Query("all", regex="^(all|fraudulent|normal)$"),
    db: Session = Depends(get_db)
):
    """
    Get recent transaction analysis history.
    
    Args:
        limit: Number of transactions to return (1-100, default 50)
        filter_type: Filter by type - 'all', 'fraudulent', or 'normal'
    
    Returns:
        List of recent transactions based on filter
    """
    # Use appropriate repository method based on filter_type
```

**Requirements:**
- Use proper FastAPI dependency injection with `Depends(get_db)`
- Add Query parameter validation (min/max values, regex)
- Include comprehensive docstrings
- Handle database errors with proper HTTP exceptions
- Return appropriate status codes

---

### 5. IMPLEMENT: app/utils/logger.py

Create a logging utility:

```python
import logging
from datetime import datetime

def setup_logger(name: str = "chainguard") -> logging.Logger:
    """
    Setup structured logger for ChainGuard
    
    Format: [TIMESTAMP] [LEVEL] [MODULE] Message
    """
    # Create logger with INFO level
    # Add console handler with formatting
    # Add file handler: logs/chainguard_{date}.log
    # Return configured logger

def log_transaction_analysis(logger, tx_hash: str, risk_score: float, prediction: str):
    """Log transaction analysis result"""
    
def log_api_request(logger, endpoint: str, method: str, status_code: int):
    """Log API request"""
    
def log_error(logger, error: Exception, context: dict = None):
    """Log error with context"""
```

---

### 6. IMPLEMENT: app/config.py

Create configuration management:

```python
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
```

---

### 7. IMPLEMENT: app/db/database.py

Create database connection:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Session:
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

---

## OUTPUT REQUIREMENTS

Generate complete, executable code for:

1. **app/db/repositories/transaction_repo.py** (full implementation)
2. **app/schemas/response.py** (full implementation)
3. **app/api/v1/dashboard.py** (full implementation)
4. **app/utils/logger.py** (full implementation)
5. **app/config.py** (full implementation)
6. **app/db/database.py** (full implementation)

---

## CODE QUALITY STANDARDS

✅ Use Python 3.10+ features (type hints, pattern matching if applicable)  
✅ Follow PEP 8 style guide  
✅ Add comprehensive docstrings (Google style)  
✅ Include error handling with try-except blocks  
✅ Use async/await properly  
✅ Add input validation  
✅ Include example usage in docstrings  
✅ Make code production-ready (no TODOs, no placeholders)  

---

## TESTING EXAMPLE

After implementation, the API should work like this:

```bash
# Start server
uvicorn app.main:app --reload

# Test dashboard stats
curl http://localhost:8000/api/v1/dashboard/stats

# Expected response:
{
  "total_scans": 1247,
  "fraud_found": 89,
  "fraud_percentage": 7.13,
  "avg_risk_score": 34.52
}

# Test top risky transactions
curl "http://localhost:8000/api/v1/dashboard/top-risky?limit=5"

# Test recent transactions with filter
curl "http://localhost:8000/api/v1/dashboard/recent?limit=20&filter_type=fraudulent"
```

---

## ADDITIONAL CONTEXT

- **Database:** PostgreSQL with SQLAlchemy ORM
- **Web Framework:** FastAPI 0.104+
- **Python Version:** 3.10+
- **Expected Load:** <1000 requests/minute
- **Response Time Target:** <200ms for dashboard endpoints

---

## DELIVERABLES

Generate the complete implementation for all 6 files with production-ready code that:
- Can be directly copied and run
- Has no syntax errors
- Includes all imports
- Has proper error handling
- Is well-documented
- Follows all requirements above

Now generate the complete implementation.
