from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class BulkAnalysisResponse(BaseModel):
    """Response for bulk upload initiation"""
    batch_id: str
    total_transactions: int
    status: str  # 'processing', 'queued'
    message: str
    estimated_time_seconds: Optional[int] = None

class BatchStatus(BaseModel):
    """Batch processing status"""
    batch_id: str
    total_count: int
    processed_count: int
    failed_count: int
    status: str  # 'processing', 'completed', 'failed'
    progress_percentage: float
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
