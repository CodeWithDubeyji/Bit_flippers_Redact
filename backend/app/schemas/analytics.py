from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, date

class TrendDataPoint(BaseModel):
    """Single data point in trend analysis"""
    date: date
    total_count: int
    fraud_count: int
    fraud_rate: float = Field(..., ge=0, le=100, description="Fraud rate as percentage")

class FraudTrendsResponse(BaseModel):
    """Fraud trends over time"""
    period: str
    start_date: datetime
    end_date: datetime
    data: List[TrendDataPoint]
    
    class Config:
        from_attributes = True

class RiskDistributionBin(BaseModel):
    """Single bin in risk distribution"""
    range: str  # e.g., "0-20"
    count: int
    percentage: float

class RiskDistributionResponse(BaseModel):
    """Risk score distribution"""
    period: str
    bins: List[RiskDistributionBin]
    total_transactions: int

class FeatureImportance(BaseModel):
    """Feature importance ranking"""
    feature_name: str
    frequency: int
    percentage: float

class FeatureImportanceResponse(BaseModel):
    """Top fraud indicators"""
    period: str
    top_features: List[FeatureImportance]

class ConfusionMatrix(BaseModel):
    """Confusion matrix for model evaluation"""
    true_negative: int
    false_positive: int
    false_negative: int
    true_positive: int

class ModelMetrics(BaseModel):
    """Model performance metrics"""
    precision: float = Field(..., ge=0, le=1)
    recall: float = Field(..., ge=0, le=1)
    f1_score: float = Field(..., ge=0, le=1)
    accuracy: float = Field(..., ge=0, le=1)

class ModelPerformanceResponse(BaseModel):
    """Model performance analysis"""
    period: str
    metrics: ModelMetrics
    confusion_matrix: ConfusionMatrix

class DatasetSummary(BaseModel):
    """Overall dataset statistics"""
    period: str
    total_transactions: int
    fraudulent_count: int
    normal_count: int
    fraud_percentage: float
    avg_risk_score: float
    most_active_day: Optional[date] = None
    date_range: str

class HourlyDistribution(BaseModel):
    """Transaction distribution by hour"""
    hour: int = Field(..., ge=0, le=23)
    count: int

class ExportResponse(BaseModel):
    """Response for analytics export"""
    file_name: str
    file_size_bytes: int
    format: str
    generated_at: datetime
    download_url: str