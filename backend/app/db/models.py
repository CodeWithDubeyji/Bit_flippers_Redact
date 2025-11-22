from sqlalchemy import Column, Integer, String, Float, Text, DateTime, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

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

class BatchJob(Base):
    __tablename__ = "batch_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String, unique=True, index=True)
    total_count = Column(Integer)
    processed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    status = Column(String)  # 'processing', 'completed', 'failed'
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)