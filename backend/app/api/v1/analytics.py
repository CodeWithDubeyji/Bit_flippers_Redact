from fastapi import APIRouter, HTTPException, Query, BackgroundTasks, Depends
from fastapi.responses import FileResponse
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from app.db.repositories.analytics_repo import AnalyticsRepository
from app.schemas.analytics import (
    FraudTrendsResponse,
    RiskDistributionResponse,
    ModelPerformanceResponse,
    FeatureImportanceResponse,
    DatasetSummary,
    ExportResponse
)
from app.utils.report_generator import ReportGenerator
from app.db.database import get_db

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/trends", response_model=FraudTrendsResponse)
async def get_fraud_trends(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db=Depends(get_db)
):
    """
    Get fraud trends over the specified time period.
    
    Returns daily fraud statistics including total transactions,
    fraudulent transactions, and fraud rates.
    """
    try:
        repo = AnalyticsRepository(db)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trends = await repo.get_fraud_trends(start_date, end_date)
        
        return FraudTrendsResponse(
            trends=trends,
            period_days=days,
            total_days=len(trends)
        )
        
    except Exception as e:
        logger.error(f"Error fetching fraud trends: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch fraud trends")

@router.get("/distribution", response_model=RiskDistributionResponse)
async def get_risk_distribution(
    bins: int = Query(10, ge=5, le=20, description="Number of risk score bins"),
    db=Depends(get_db)
):
    """
    Get risk score distribution across all transactions.
    
    Returns histogram data showing how risk scores are distributed.
    """
    try:
        repo = AnalyticsRepository(db)
        distribution = await repo.get_risk_distribution(bins)
        
        return RiskDistributionResponse(
            distribution=distribution,
            bins=bins,
            total_transactions=sum(dist['count'] for dist in distribution)
        )
        
    except Exception as e:
        logger.error(f"Error fetching risk distribution: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch risk distribution")

@router.get("/performance", response_model=ModelPerformanceResponse)
async def get_model_performance(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db=Depends(get_db)
):
    """
    Get model performance metrics over the specified time period.
    
    Returns precision, recall, F1-score, and accuracy metrics.
    """
    try:
        repo = AnalyticsRepository(db)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        metrics = await repo.calculate_model_metrics(start_date, end_date)
        
        return ModelPerformanceResponse(
            metrics=metrics,
            period_days=days,
            calculated_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error calculating model performance: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate model performance")

@router.get("/indicators", response_model=FeatureImportanceResponse)
async def get_top_fraud_indicators(
    limit: int = Query(20, ge=1, le=100, description="Number of top indicators to return"),
    db=Depends(get_db)
):
    """
    Get top fraud indicators based on feature importance.
    
    Returns the most important features for fraud detection.
    """
    try:
        repo = AnalyticsRepository(db)
        indicators = await repo.get_top_fraud_indicators(limit)
        
        return FeatureImportanceResponse(
            period="30 days",
            top_features=indicators
        )
        
    except Exception as e:
        logger.error(f"Error fetching fraud indicators: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch fraud indicators")

@router.get("/summary", response_model=DatasetSummary)
async def get_analytics_summary(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db=Depends(get_db)
):
    """
    Get comprehensive analytics summary.
    
    Returns overall statistics, trends, and key metrics.
    """
    try:
        repo = AnalyticsRepository(db)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        summary = await repo.get_analytics_summary(start_date, end_date)
        
        return DatasetSummary(
            period=f"{days} days",
            total_transactions=summary.get('total', 0),
            fraudulent_count=summary.get('fraudulent', 0),
            normal_count=summary.get('normal', 0),
            fraud_percentage=summary.get('fraud_percentage', 0),
            avg_risk_score=summary.get('avg_risk', 0),
            most_active_day=summary.get('most_active_day'),
            date_range=f"{start_date.date()} to {end_date.date()}"
        )
        
    except Exception as e:
        logger.error(f"Error generating analytics summary: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate analytics summary")

@router.post("/export", response_model=ExportResponse)
async def export_analytics_report(
    background_tasks: BackgroundTasks,
    format: str = Query("pdf", regex="^(pdf|csv)$", description="Export format"),
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db=Depends(get_db)
):
    """
    Export comprehensive analytics report.
    
    Generates and returns a downloadable report file.
    """
    try:
        repo = AnalyticsRepository(db)
        generator = ReportGenerator()
        
        # Gather all analytics data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        trends = await repo.get_fraud_trends(start_date, end_date)
        metrics = await repo.calculate_model_metrics(start_date, end_date)
        indicators = await repo.get_top_fraud_indicators(10)
        summary = await repo.get_analytics_summary(start_date, end_date)
        
        data = {
            'trends': trends,
            'metrics': metrics,
            'features': indicators,
            'summary': summary
        }
        
        # Generate report in background
        report_path = await generator.generate_analytics_report(data, format)
        
        # Return file response
        filename = report_path.split('/')[-1]
        return FileResponse(
            path=report_path,
            filename=filename,
            media_type='application/pdf' if format == 'pdf' else 'text/csv'
        )
        
    except Exception as e:
        logger.error(f"Error exporting analytics report: {e}")
        raise HTTPException(status_code=500, detail="Failed to export analytics report")
