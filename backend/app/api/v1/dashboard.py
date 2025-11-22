from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.repositories.transaction_repo import TransactionRepository
from app.schemas.response import DashboardStats, RecentTransaction, RiskyTransaction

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
    try:
        repo = TransactionRepository(db)
        total_scans = await repo.count_total()
        fraud_found = await repo.count_fraudulent()
        avg_risk_score = await repo.get_average_risk_score()
        
        fraud_percentage = (fraud_found / total_scans * 100) if total_scans > 0 else 0.0
        avg_risk_score = round(avg_risk_score, 2)
        
        return DashboardStats(
            total_scans=total_scans,
            fraud_found=fraud_found,
            fraud_percentage=round(fraud_percentage, 2),
            avg_risk_score=avg_risk_score
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch dashboard stats")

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
    try:
        repo = TransactionRepository(db)
        transactions = await repo.get_top_risky(limit)
        return transactions
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch top risky transactions")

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
    try:
        repo = TransactionRepository(db)
        if filter_type == "all":
            transactions = await repo.get_recent_all(limit)
        elif filter_type == "fraudulent":
            transactions = await repo.get_recent_fraudulent(limit)
        elif filter_type == "normal":
            transactions = await repo.get_recent_normal(limit)
        else:
            transactions = []
        return transactions
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to fetch recent transactions")
