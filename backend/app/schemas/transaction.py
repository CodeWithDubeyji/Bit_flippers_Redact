from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict
from datetime import datetime

class TransactionInput(BaseModel):
    """Schema for single transaction upload"""
    tx_hash: Optional[str] = Field(None, description="Transaction hash (optional)")
    sender_address: str = Field(..., min_length=42, max_length=42, description="Sender wallet address")
    receiver_address: str = Field(..., min_length=42, max_length=42, description="Receiver wallet address")
    value: float = Field(..., ge=0, description="Transaction value in ETH")
    gas_used: int = Field(..., ge=0, description="Gas used")
    gas_price: float = Field(..., ge=0, description="Gas price in Gwei")
    block_number: Optional[int] = Field(None, ge=0, description="Block number")
    timestamp: Optional[datetime] = Field(None, description="Transaction timestamp")
    
    # Optional advanced features (for users who have them)
    nonce: Optional[int] = None
    transaction_index: Optional[int] = None
    cumulative_gas_used: Optional[int] = None
    
    @validator('sender_address', 'receiver_address')
    def validate_ethereum_address(cls, v):
        """Validate Ethereum address format (0x + 40 hex chars)"""
        if not v.startswith('0x'):
            raise ValueError('Address must start with 0x')
        if len(v) != 42:
            raise ValueError('Address must be 42 characters long')
        try:
            int(v[2:], 16)  # Check if hex
        except ValueError:
            raise ValueError('Address must be valid hex')
        return v.lower()  # Normalize to lowercase

class TransactionAnalysis(BaseModel):
    """Schema for transaction analysis response"""
    id: int
    tx_hash: str
    sender_address: str
    receiver_address: str
    value: float
    gas_used: int
    gas_price: float
    block_number: Optional[int]
    
    # Analysis results
    risk_score: float = Field(..., ge=0, le=100)
    prediction: str  # 'normal' or 'fraudulent'
    confidence: float = Field(..., ge=0, le=1)
    alert_message: str
    
    # Feature importance
    top_features: Optional[List[Dict]] = None
    
    # Metadata
    analyzed_at: datetime
    
    class Config:
        from_attributes = True

class TransactionFeatures(BaseModel):
    """Schema for detailed feature breakdown"""
    tx_id: int
    features: Dict[str, float]
    feature_count: int
    feature_categories: Dict[str, List[float]] = Field(
        default_factory=lambda: {
            "basic": [],
            "gas_metrics": [],
            "temporal": [],
            "value": [],
            "address": []
        }
    )
