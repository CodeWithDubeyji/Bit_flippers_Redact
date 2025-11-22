from pydantic import BaseModel
from datetime import datetime
from typing import List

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
