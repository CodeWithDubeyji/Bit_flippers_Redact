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
        "address": features[20:25],
        "defi": features[25:35],
        "event": features[35:43],
        "multichain": features[43:49],
        "network": features[49:64],
        "behavioral": features[64:79]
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
