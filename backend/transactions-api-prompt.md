# ChainGuard Transaction API Implementation Prompt

## Overview

You are building a DeFi fraud detection system called **ChainGuard**. Generate complete, production-ready code for the Transaction API endpoints that handle single/bulk transaction uploads, ML-based fraud analysis, and result retrieval.

---

## PROJECT CONTEXT

ChainGuard is a DeFi transaction fraud detection system that:
- Accepts **single transaction uploads** (manual form input)
- Accepts **bulk CSV uploads** (up to 50,000 transactions)
- Uses ML models (XGBoost/GNN) to predict fraud with risk scores 0-100
- Extracts 79 features from transaction data
- Stores analysis results in PostgreSQL
- Provides detailed transaction analysis with explainability

**Important:** This is the core analysis engine - users upload transactions, system analyzes them, and stores results.

---

## FILE STRUCTURE

```
chainguard-backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── transactions.py       # IMPLEMENT THIS
│   ├── core/
│   │   └── ml/
│   │       ├── feature_extractor.py  # IMPLEMENT THIS
│   │       ├── risk_scorer.py        # IMPLEMENT THIS
│   │       └── model_loader.py       # IMPLEMENT THIS
│   ├── db/
│   │   └── repositories/
│   │       └── transaction_repo.py   # EXTEND THIS (add more methods)
│   ├── schemas/
│   │   ├── transaction.py            # IMPLEMENT THIS
│   │   └── upload.py                 # IMPLEMENT THIS
│   └── utils/
│       └── csv_parser.py             # IMPLEMENT THIS
```

---

## REQUIREMENTS

### 1. EXTEND: app/db/repositories/transaction_repo.py

Add these methods to the existing `TransactionRepository` class:

```python
class TransactionRepository:
    # ... existing methods from dashboard implementation ...
    
    # Transaction CRUD Operations
    async def create(self, transaction_data: dict) -> Transaction:
        """Create a new transaction record"""
        # Insert into database and return created Transaction object
    
    async def get_by_id(self, tx_id: int) -> Optional[Transaction]:
        """Get transaction by ID"""
        # Return full Transaction object or None
    
    async def get_by_hash(self, tx_hash: str) -> Optional[Transaction]:
        """Get transaction by hash (for caching check)"""
    
    async def get_features(self, tx_id: int) -> Optional[dict]:
        """Get all 79 features for a transaction"""
        # Return features JSON field
    
    async def find_similar(self, tx_id: int, limit: int = 5) -> List[Transaction]:
        """Find similar transactions based on risk score and prediction"""
        # Find transactions with similar risk_score (±10 points) and same prediction
    
    # Batch Operations
    async def create_batch(self, batch_id: str, total_count: int, status: str):
        """Create a batch job record"""
        # Insert into batch_jobs table
    
    async def update_batch(self, batch_id: str, status: str, processed: int, failed: int):
        """Update batch job status"""
    
    async def get_batch_status(self, batch_id: str) -> Optional[dict]:
        """Get batch job status"""
        # Return batch info with progress
```

**Requirements:**
- Use SQLAlchemy ORM queries
- Return None for not found (don't raise exceptions in repo)
- Add proper error handling with try-except
- Use type hints and docstrings

---

### 2. IMPLEMENT: app/schemas/transaction.py

Create Pydantic models for transaction input and output:

```python
from pydantic import BaseModel, Field, validator
from typing import Optional, List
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
    top_features: Optional[List[dict]] = None
    
    # Metadata
    analyzed_at: datetime
    
    class Config:
        from_attributes = True

class TransactionFeatures(BaseModel):
    """Schema for detailed feature breakdown"""
    tx_id: int
    features: dict
    feature_count: int
    feature_categories: dict = Field(
        default_factory=lambda: {
            "basic": [],
            "gas_metrics": [],
            "temporal": [],
            "defi_protocol": [],
            "event_based": []
        }
    )
```

---

### 3. IMPLEMENT: app/schemas/upload.py

Create schemas for bulk upload:

```python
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
```

---

### 4. IMPLEMENT: app/core/ml/feature_extractor.py

Create feature extraction from transaction data:

```python
from typing import Dict, Any
import numpy as np
from datetime import datetime

class FeatureExtractor:
    """Extract 79 features from transaction data for ML model"""
    
    def __init__(self):
        self.feature_names = self._get_feature_names()
    
    async def extract(self, transaction_data: dict) -> np.ndarray:
        """
        Extract features from transaction data.
        
        Args:
            transaction_data: Dictionary with transaction fields
        
        Returns:
            numpy array of 79 features
        """
        features = {}
        
        # Basic features (8 features)
        features.update(self._extract_basic_features(transaction_data))
        
        # Gas metrics (5 features)
        features.update(self._extract_gas_features(transaction_data))
        
        # Temporal features (3 features)
        features.update(self._extract_temporal_features(transaction_data))
        
        # Value features (4 features)
        features.update(self._extract_value_features(transaction_data))
        
        # Address features (5 features)
        features.update(self._extract_address_features(transaction_data))
        
        # For production: Add 50 more DeFi-specific features
        # (protocol interactions, event-based, multi-chain, etc.)
        features.update(self._extract_placeholder_features(50))
        
        # Convert to numpy array in correct order
        feature_array = np.array([features[name] for name in self.feature_names])
        
        return feature_array
    
    def _extract_basic_features(self, data: dict) -> dict:
        """Extract basic transaction features"""
        return {
            'value': float(data.get('value', 0)),
            'gas_used': float(data.get('gas_used', 0)),
            'gas_price': float(data.get('gas_price', 0)),
            'block_number': float(data.get('block_number', 0)),
            'nonce': float(data.get('nonce', 0)),
            'transaction_index': float(data.get('transaction_index', 0)),
            'has_block_number': 1.0 if data.get('block_number') else 0.0,
            'has_timestamp': 1.0 if data.get('timestamp') else 0.0,
        }
    
    def _extract_gas_features(self, data: dict) -> dict:
        """Extract gas-related features"""
        gas_used = float(data.get('gas_used', 0))
        gas_price = float(data.get('gas_price', 0))
        
        return {
            'total_gas_cost': gas_used * gas_price,
            'gas_efficiency': gas_used / max(gas_price, 1),
            'is_high_gas': 1.0 if gas_price > 100 else 0.0,  # >100 Gwei
            'is_low_gas': 1.0 if gas_price < 20 else 0.0,   # <20 Gwei
            'cumulative_gas_used': float(data.get('cumulative_gas_used', gas_used)),
        }
    
    def _extract_temporal_features(self, data: dict) -> dict:
        """Extract time-based features"""
        timestamp = data.get('timestamp')
        
        if timestamp:
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            hour = timestamp.hour
            day_of_week = timestamp.weekday()
        else:
            hour = 12  # Default midday
            day_of_week = 3  # Default Wednesday
        
        return {
            'hour_of_day': float(hour),
            'day_of_week': float(day_of_week),
            'is_weekend': 1.0 if day_of_week >= 5 else 0.0,
        }
    
    def _extract_value_features(self, data: dict) -> dict:
        """Extract value-based features"""
        value = float(data.get('value', 0))
        
        return {
            'value_log': np.log1p(value),  # Log transformation
            'is_large_value': 1.0 if value > 10 else 0.0,  # >10 ETH
            'is_micro_value': 1.0 if value < 0.01 else 0.0,  # <0.01 ETH
            'is_zero_value': 1.0 if value == 0 else 0.0,
        }
    
    def _extract_address_features(self, data: dict) -> dict:
        """Extract address-based features"""
        sender = data.get('sender_address', '0x' + '0' * 40)
        receiver = data.get('receiver_address', '0x' + '0' * 40)
        
        return {
            'sender_entropy': self._calculate_address_entropy(sender),
            'receiver_entropy': self._calculate_address_entropy(receiver),
            'address_similarity': self._calculate_address_similarity(sender, receiver),
            'is_contract_receiver': 1.0 if receiver.startswith('0x0') else 0.0,
            'same_address': 1.0 if sender == receiver else 0.0,
        }
    
    def _calculate_address_entropy(self, address: str) -> float:
        """Calculate entropy of address (simple heuristic)"""
        if not address or len(address) < 10:
            return 0.0
        unique_chars = len(set(address.lower()))
        return float(unique_chars) / 16.0  # Normalize to 0-1
    
    def _calculate_address_similarity(self, addr1: str, addr2: str) -> float:
        """Calculate similarity between addresses"""
        if not addr1 or not addr2:
            return 0.0
        matching_chars = sum(c1 == c2 for c1, c2 in zip(addr1.lower(), addr2.lower()))
        return float(matching_chars) / max(len(addr1), len(addr2))
    
    def _extract_placeholder_features(self, count: int) -> dict:
        """
        Placeholder for additional DeFi features.
        In production, these would be real protocol interactions,
        event-based features, multi-chain data, etc.
        """
        return {f'feature_{i+26}': 0.0 for i in range(count)}
    
    def _get_feature_names(self) -> list:
        """Get ordered list of all feature names"""
        basic = ['value', 'gas_used', 'gas_price', 'block_number', 'nonce', 
                'transaction_index', 'has_block_number', 'has_timestamp']
        gas = ['total_gas_cost', 'gas_efficiency', 'is_high_gas', 'is_low_gas', 
               'cumulative_gas_used']
        temporal = ['hour_of_day', 'day_of_week', 'is_weekend']
        value = ['value_log', 'is_large_value', 'is_micro_value', 'is_zero_value']
        address = ['sender_entropy', 'receiver_entropy', 'address_similarity', 
                   'is_contract_receiver', 'same_address']
        placeholder = [f'feature_{i+26}' for i in range(50)]
        
        return basic + gas + temporal + value + address + placeholder
```

---

### 5. IMPLEMENT: app/core/ml/risk_scorer.py

Create risk scoring logic:

```python
from typing import List, Dict, Tuple
import numpy as np

class RiskScorer:
    """Convert ML predictions to risk scores and alerts"""
    
    def calculate(self, prediction: int, confidence: float) -> float:
        """
        Calculate risk score (0-100) from prediction and confidence.
        
        Args:
            prediction: 0 (normal) or 1 (fraudulent)
            confidence: Model confidence (0-1)
        
        Returns:
            Risk score between 0-100
        """
        if prediction == 0:  # Normal
            # Low risk: 0-40 based on inverse confidence
            risk_score = (1 - confidence) * 40
        else:  # Fraudulent
            # High risk: 60-100 based on confidence
            risk_score = 60 + (confidence * 40)
        
        return round(risk_score, 2)
    
    def get_alert_message(self, risk_score: float) -> str:
        """
        Generate alert message based on risk score.
        
        Args:
            risk_score: Risk score (0-100)
        
        Returns:
            Human-readable alert message
        """
        if risk_score >= 80:
            return "🔴 HIGH RISK: Immediate Investigation Required - Strong fraud indicators detected"
        elif risk_score >= 60:
            return "🟠 MEDIUM-HIGH RISK: Flag for Review - Multiple suspicious patterns found"
        elif risk_score >= 40:
            return "🟡 MEDIUM RISK: Monitor Closely - Some anomalies detected"
        elif risk_score >= 20:
            return "🟢 LOW RISK: Appears Normal - Minor irregularities within acceptable range"
        else:
            return "✅ VERY LOW RISK: Transaction appears legitimate"
    
    def get_top_contributing_features(
        self, 
        features: np.ndarray, 
        feature_importance: np.ndarray, 
        top_n: int = 10
    ) -> List[Dict]:
        """
        Get top N features contributing to the prediction.
        
        Args:
            features: Feature values array
            feature_importance: Feature importance scores from model
            top_n: Number of top features to return
        
        Returns:
            List of dicts with feature name, value, and importance
        """
        if len(feature_importance) == 0:
            return []
        
        # Get top N indices
        top_indices = np.argsort(feature_importance)[-top_n:][::-1]
        
        feature_names = [
            "Gas Usage Pattern", "Transaction Value", "Gas Price", 
            "Time of Day", "Address Entropy", "Transaction Frequency",
            "Nonce Pattern", "Value Anomaly", "Gas Efficiency", "Block Timing"
        ]
        
        top_features = []
        for idx in top_indices[:len(feature_names)]:
            top_features.append({
                "name": feature_names[idx] if idx < len(feature_names) else f"Feature_{idx}",
                "value": float(features[idx]) if idx < len(features) else 0.0,
                "importance": float(feature_importance[idx]) * 100,  # Convert to percentage
                "importance_normalized": float(feature_importance[idx])
            })
        
        return top_features
```

---

### 6. IMPLEMENT: app/core/ml/model_loader.py

Create ML model loading and management:

```python
import pickle
import torch
from pathlib import Path
from typing import Optional, Dict
import numpy as np

class ModelLoader:
    """Load and manage ML models"""
    
    def __init__(self, model_path: str = "./models"):
        self.model_path = Path(model_path)
        self.models: Dict = {}
        self.active_model_name: Optional[str] = None
    
    async def load_models(self):
        """Load all available models from disk"""
        print("🔄 Loading ML models...")
        
        # Load XGBoost model
        xgboost_path = self.model_path / "xgboost_v2.1.pkl"
        if xgboost_path.exists():
            with open(xgboost_path, 'rb') as f:
                self.models['xgboost'] = pickle.load(f)
            print("✅ XGBoost model loaded")
        else:
            # Create a dummy model for development
            self.models['xgboost'] = DummyModel()
            print("⚠️  Using dummy XGBoost model (no trained model found)")
        
        # Set active model
        self.active_model_name = 'xgboost'
        print(f"✅ Active model: {self.active_model_name}")
    
    def get_active_model(self):
        """Get the currently active model"""
        if not self.models:
            raise RuntimeError("No models loaded. Call load_models() first.")
        return self.models[self.active_model_name]
    
    def get_model(self, name: str):
        """Get a specific model by name"""
        if name not in self.models:
            raise ValueError(f"Model '{name}' not found. Available: {list(self.models.keys())}")
        return self.models[name]

class DummyModel:
    """Dummy model for development/testing when real model not available"""
    
    def __init__(self):
        self.feature_importances_ = np.random.random(79)
        self.feature_importances_ = self.feature_importances_ / self.feature_importances_.sum()
    
    def predict(self, X):
        """Predict class (0 or 1)"""
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        # Simple heuristic: high gas + high value = suspicious
        predictions = []
        for features in X:
            # Check if high gas (index 1) and high value (index 0)
            if features[1] > 100000 and features[0] > 5:
                predictions.append(1)  # Fraudulent
            else:
                predictions.append(0)  # Normal
        
        return np.array(predictions)
    
    def predict_proba(self, X):
        """Predict probability for each class"""
        X = np.array(X)
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        predictions = self.predict(X)
        probas = []
        
        for pred in predictions:
            if pred == 1:
                # Fraudulent: high confidence
                probas.append([0.2, 0.8])
            else:
                # Normal: high confidence
                probas.append([0.85, 0.15])
        
        return np.array(probas)
```

---

### 7. IMPLEMENT: app/utils/csv_parser.py

Create CSV parsing utility:

```python
from typing import List, Dict
import pandas as pd
from fastapi import UploadFile, HTTPException
import io

class CSVParser:
    """Parse and validate CSV uploads for bulk transaction analysis"""
    
    REQUIRED_COLUMNS = ['sender_address', 'receiver_address', 'value', 'gas_used']
    OPTIONAL_COLUMNS = [
        'tx_hash', 'gas_price', 'block_number', 'timestamp', 
        'nonce', 'transaction_index', 'cumulative_gas_used'
    ]
    MAX_ROWS = 50000
    
    async def parse(self, file: UploadFile) -> List[Dict]:
        """
        Parse CSV file and return list of transaction dictionaries.
        
        Args:
            file: FastAPI UploadFile object
        
        Returns:
            List of transaction dictionaries
        
        Raises:
            HTTPException: If CSV is invalid or too large
        """
        # Read file content
        content = await file.read()
        
        try:
            # Parse CSV
            df = pd.read_csv(io.BytesIO(content))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid CSV format: {str(e)}"
            )
        
        # Validate row count
        if len(df) > self.MAX_ROWS:
            raise HTTPException(
                status_code=400,
                detail=f"CSV too large. Maximum {self.MAX_ROWS} rows allowed, got {len(df)}"
            )
        
        if len(df) == 0:
            raise HTTPException(
                status_code=400,
                detail="CSV file is empty"
            )
        
        # Validate required columns
        missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in df.columns]
        if missing_cols:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {', '.join(missing_cols)}"
            )
        
        # Convert to list of dictionaries
        transactions = []
        for idx, row in df.iterrows():
            try:
                tx = self._parse_row(row)
                transactions.append(tx)
            except ValueError as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid data in row {idx + 2}: {str(e)}"
                )
        
        return transactions
    
    def _parse_row(self, row: pd.Series) -> Dict:
        """Parse a single CSV row into transaction dict"""
        tx = {}
        
        # Required fields
        tx['sender_address'] = str(row['sender_address']).strip()
        tx['receiver_address'] = str(row['receiver_address']).strip()
        tx['value'] = float(row['value'])
        tx['gas_used'] = int(row['gas_used'])
        
        # Validate addresses
        if not tx['sender_address'].startswith('0x') or len(tx['sender_address']) != 42:
            raise ValueError(f"Invalid sender address: {tx['sender_address']}")
        if not tx['receiver_address'].startswith('0x') or len(tx['receiver_address']) != 42:
            raise ValueError(f"Invalid receiver address: {tx['receiver_address']}")
        
        # Validate numbers
        if tx['value'] < 0:
            raise ValueError("Value must be non-negative")
        if tx['gas_used'] < 0:
            raise ValueError("Gas used must be non-negative")
        
        # Optional fields
        for col in self.OPTIONAL_COLUMNS:
            if col in row and pd.notna(row[col]):
                if col in ['gas_price', 'value']:
                    tx[col] = float(row[col])
                elif col in ['block_number', 'nonce', 'transaction_index', 'cumulative_gas_used']:
                    tx[col] = int(row[col])
                else:
                    tx[col] = str(row[col])
        
        # Set default gas_price if not provided
        if 'gas_price' not in tx:
            tx['gas_price'] = 50.0  # Default 50 Gwei
        
        return tx
    
    def generate_sample_csv(self) -> str:
        """Generate sample CSV template"""
        sample_data = {
            'tx_hash': ['0xabc123...', '0xdef456...'],
            'sender_address': ['0x742d35Cc6634C0532925a3b844' + '0' * 18, 
                              '0x8f3bC2d910e5a1b4c3d8e2f7a9' + '0' * 18],
            'receiver_address': ['0x1a2b3c4d5e6f7g8h9i0j1k2l3m' + '0' * 18,
                                '0x9z8y7x6w5v4u3t2s1r0q9p8o7n' + '0' * 18],
            'value': [2.5, 0.1],
            'gas_used': [21000, 45000],
            'gas_price': [50, 30],
            'block_number': [18942847, 18942850]
        }
        
        df = pd.DataFrame(sample_data)
        return df.to_csv(index=False)
```

---

### 8. IMPLEMENT: app/api/v1/transactions.py

Create FastAPI router with all transaction endpoints:

```python
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import datetime

from app.db.database import get_db
from app.core.ml.model_loader import ModelLoader
from app.core.ml.feature_extractor import FeatureExtractor
from app.core.ml.risk_scorer import RiskScorer
from app.schemas.transaction import TransactionInput, TransactionAnalysis, TransactionFeatures
from app.schemas.upload import BulkAnalysisResponse, BatchStatus
from app.utils.csv_parser import CSVParser
from app.utils.logger import setup_logger

router = APIRouter()
logger = setup_logger()

@router.post("/analyze", response_model=TransactionAnalysis)
async def analyze_single_transaction(
    transaction: TransactionInput,
    db: Session = Depends(get_db)
):
    """
    Analyze a single transaction for fraud detection.
    
    Args:
        transaction: Transaction details (sender, receiver, value, gas, etc.)
    
    Returns:
        TransactionAnalysis with risk score and prediction
    """
    from app.db.repositories.transaction_repo import TransactionRepository
    from app.main import app  # Get app instance for model_loader
    
    try:
        repo = TransactionRepository(db)
        
        # Extract features
        feature_extractor = FeatureExtractor()
        features = await feature_extractor.extract(transaction.dict())
        
        # Get model and predict
        model_loader = app.state.model_loader
        model = model_loader.get_active_model()
        
        prediction = model.predict([features])[0]
        confidence = model.predict_proba([features])[0][1]
        
        # Calculate risk score
        risk_scorer = RiskScorer()
        risk_score = risk_scorer.calculate(prediction, confidence)
        alert_message = risk_scorer.get_alert_message(risk_score)
        
        # Get feature importance
        feature_importance = getattr(model, 'feature_importances_', [])
        top_features = risk_scorer.get_top_contributing_features(
            features, feature_importance, top_n=10
        )
        
        # Save to database
        result = await repo.create({
            "tx_hash": transaction.tx_hash or f"manual_{uuid.uuid4().hex[:16]}",
            "sender_address": transaction.sender_address,
            "receiver_address": transaction.receiver_address,
            "value": transaction.value,
            "gas_used": transaction.gas_used,
            "gas_price": transaction.gas_price,
            "block_number": transaction.block_number,
            "risk_score": risk_score,
            "prediction": "fraudulent" if prediction == 1 else "normal",
            "confidence": float(confidence),
            "alert_message": alert_message,
            "features": features.tolist(),
            "top_features": top_features,
            "analyzed_at": datetime.utcnow()
        })
        
        logger.info(f"Analyzed transaction: {result.tx_hash} - Risk: {risk_score}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error analyzing transaction: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/bulk-upload", response_model=BulkAnalysisResponse)
async def bulk_upload_transactions(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Upload CSV file with multiple transactions for bulk analysis.
    
    Args:
        file: CSV file with transaction data
    
    Returns:
        BulkAnalysisResponse with batch ID and status
    """
    try:
        # Parse CSV
        parser = CSVParser()
        transactions = await parser.parse(file)
        
        # Generate batch ID
        batch_id = f"batch_{uuid.uuid4().hex[:16]}"
        
        # Queue background processing
        background_tasks.add_task(
            process_bulk_transactions,
            transactions,
            batch_id,
            db
        )
        
        logger.info(f"Bulk upload initiated: {batch_id} ({len(transactions)} transactions)")
        
        # Estimate processing time (2 seconds per transaction)
        estimated_time = len(transactions) * 2
        
        return {
            "batch_id": batch_id,
            "total_transactions": len(transactions),
            "status": "processing",
            "message": f"Processing {len(transactions)} transactions in background",
            "estimated_time_seconds": estimated_time
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bulk upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@router.get("/batch/{batch_id}", response_model=BatchStatus)
async def get_batch_status(
    batch_id: str,
    db: Session = Depends(get_db)
):
    """
    Get status of bulk upload batch.
    
    Args:
        batch_id: Batch identifier
    
    Returns:
        BatchStatus with progress information
    """
    from app.db.repositories.transaction_repo import TransactionRepository
    
    repo = TransactionRepository(db)
    status = await repo.get_batch_status(batch_id)
    
    if not status:
        raise HTTPException(status_code=404, detail="Batch not found")
    
    return status

@router.get("/{tx_id}", response_model=TransactionAnalysis)
async def get_transaction_details(
    tx_id: int,
    db: Session = Depends(get_db)
):
    """
    Get detailed analysis of a transaction by ID.
    
    Args:
        tx_id: Transaction database ID
    
    Returns:
        TransactionAnalysis with full details
    """
    from app.db.repositories.transaction_repo import TransactionRepository
    
    repo = TransactionRepository(db)
    transaction = await repo.get_by_id(tx_id)
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return transaction

@router.get("/{tx_id}/features", response_model=TransactionFeatures)
async def get_transaction_features(
    tx_id: int,
    db: Session = Depends(get_db)
):
    """
    Get all 79 features for a transaction.
    
    Args:
        tx_id: Transaction database ID
    
    Returns:
        TransactionFeatures with feature breakdown
    """
    from app.db.repositories.transaction_repo import TransactionRepository
    
    repo = TransactionRepository(db)
    features = await repo.get_features(tx_id)
    
    if not features:
        raise HTTPException(status_code=404, detail="Features not found")
    
    # Categorize features
    feature_categories = {
        "basic": features[:8],
        "gas_metrics": features[8:13],
        "temporal": features[13:16],
        "value": features[16:20],
        "address": features[20:25]
    }
    
    return {
        "tx_id": tx_id,
        "features": {f"feature_{i}": v for i, v in enumerate(features)},
        "feature_count": len(features),
        "feature_categories": feature_categories
    }

@router.get("/{tx_id}/similar")
async def get_similar_transactions(
    tx_id: int,
    limit: int = 5,
    db: Session = Depends(get_db)
):
    """
    Find similar transaction patterns.
    
    Args:
        tx_id: Transaction database ID
        limit: Number of similar transactions to return
    
    Returns:
        List of similar transactions
    """
    from app.db.repositories.transaction_repo import TransactionRepository
    
    repo = TransactionRepository(db)
    similar = await repo.find_similar(tx_id, limit=limit)
    
    return {
        "tx_id": tx_id,
        "similar_transactions": similar,
        "count": len(similar)
    }

@router.get("/csv-template")
async def download_csv_template():
    """
    Download sample CSV template for bulk upload.
    
    Returns:
        CSV file response
    """
    from fastapi.responses import Response
    
    parser = CSVParser()
    csv_content = parser.generate_sample_csv()
    
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=transaction_template.csv"}
    )

# Background task
async def process_bulk_transactions(
    transactions: List[dict],
    batch_id: str,
    db: Session
):
    """Process bulk transactions in background"""
    from app.db.repositories.transaction_repo import TransactionRepository
    from app.main import app
    
    repo = TransactionRepository(db)
    feature_extractor = FeatureExtractor()
    model_loader = app.state.model_loader
    model = model_loader.get_active_model()
    risk_scorer = RiskScorer()
    
    # Create batch record
    await repo.create_batch(batch_id, len(transactions), "processing")
    
    processed = 0
    failed = 0
    
    for tx_data in transactions:
        try:
            # Extract features
            features = await feature_extractor.extract(tx_data)
            
            # Predict
            prediction = model.predict([features])[0]
            confidence = model.predict_proba([features])[0][1]
            risk_score = risk_scorer.calculate(prediction, confidence)
            alert_message = risk_scorer.get_alert_message(risk_score)
            
            # Save
            await repo.create({
                "batch_id": batch_id,
                "tx_hash": tx_data.get("tx_hash", f"bulk_{uuid.uuid4().hex[:16]}"),
                "sender_address": tx_data.get("sender_address"),
                "receiver_address": tx_data.get("receiver_address"),
                "value": tx_data.get("value"),
                "gas_used": tx_data.get("gas_used"),
                "gas_price": tx_data.get("gas_price", 50.0),
                "block_number": tx_data.get("block_number"),
                "risk_score": risk_score,
                "prediction": "fraudulent" if prediction == 1 else "normal",
                "confidence": float(confidence),
                "alert_message": alert_message,
                "features": features.tolist()
            })
            
            processed += 1
            
        except Exception as e:
            logger.error(f"Error processing transaction in batch {batch_id}: {e}")
            failed += 1
    
    # Update batch status
    await repo.update_batch(batch_id, "completed", processed, failed)
    logger.info(f"Batch {batch_id} completed: {processed} processed, {failed} failed")
```

---

## OUTPUT REQUIREMENTS

Generate complete, executable code for:

1. **app/core/ml/feature_extractor.py** (full implementation)
2. **app/core/ml/risk_scorer.py** (full implementation)
3. **app/core/ml/model_loader.py** (full implementation)
4. **app/utils/csv_parser.py** (full implementation)
5. **app/schemas/transaction.py** (full implementation)
6. **app/schemas/upload.py** (full implementation)
7. **app/api/v1/transactions.py** (full implementation)
8. **app/db/repositories/transaction_repo.py** (EXTEND with new methods)

---

## CODE QUALITY STANDARDS

✅ Use Python 3.10+ features (type hints, pattern matching if applicable)  
✅ Follow PEP 8 style guide  
✅ Add comprehensive docstrings (Google style)  
✅ Include error handling with try-except blocks  
✅ Use async/await properly  
✅ Add input validation (Pydantic validators)  
✅ Make code production-ready (no TODOs, no placeholders)  
✅ Include proper logging throughout

---

## TESTING EXAMPLE

```bash
# Test single transaction analysis
curl -X POST http://localhost:8000/api/v1/transactions/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "sender_address": "0x742d35Cc6634C0532925a3b844bc454e4438f44e",
    "receiver_address": "0x8f3bC2d910e5a1b4c3d8e2f7a9c6b5d4e3f2a1b0",
    "value": 2.5,
    "gas_used": 21000,
    "gas_price": 50
  }'

# Expected response:
{
  "id": 1,
  "tx_hash": "manual_abc123",
  "risk_score": 15.5,
  "prediction": "normal",
  "confidence": 0.85,
  "alert_message": "✅ VERY LOW RISK: Transaction appears legitimate",
  "top_features": [...]
}

# Test bulk upload
curl -X POST http://localhost:8000/api/v1/transactions/bulk-upload \
  -F "file=@transactions.csv"

# Check batch status
curl http://localhost:8000/api/v1/transactions/batch/batch_xyz789

# Get transaction details
curl http://localhost:8000/api/v1/transactions/1

# Download CSV template
curl http://localhost:8000/api/v1/transactions/csv-template -o template.csv
```

---

## ADDITIONAL CONTEXT

- **ML Framework:** scikit-learn / XGBoost for classification
- **Feature Count:** 79 features (25 implemented, 54 placeholders for production)
- **Background Tasks:** FastAPI BackgroundTasks for async bulk processing
- **File Upload:** Max 50MB CSV files (~50,000 transactions)
- **Processing Speed:** Target 2 seconds per transaction
- **Database:** Use SQLAlchemy ORM with async patterns where possible

---

## DELIVERABLES

Generate the complete implementation for all 8 files with production-ready code that:
- Handles single and bulk transaction uploads
- Extracts features from transaction data
- Integrates with ML models for predictions
- Calculates risk scores with explainability
- Processes CSV files with validation
- Manages background batch jobs
- Includes comprehensive error handling
- Has proper logging and monitoring

Now generate the complete implementation.
