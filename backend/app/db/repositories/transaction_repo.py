from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional, Dict
from datetime import datetime
from app.db.models import Transaction, BatchJob

class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db
    
    async def count_total(self) -> int:
        """
        Count all transactions in database
        
        Returns:
            Total number of transactions
        """
        try:
            return self.db.query(Transaction).count()
        except Exception as e:
            # Handle error, perhaps log
            return 0
    
    async def count_fraudulent(self) -> int:
        """
        Count transactions where prediction == 'fraudulent'
        
        Returns:
            Number of fraudulent transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'fraudulent').count()
        except Exception as e:
            return 0
    
    async def get_average_risk_score(self) -> float:
        """
        Calculate average of all risk_score values
        
        Returns:
            Average risk score, 0.0 if no transactions
        """
        try:
            result = self.db.query(func.avg(Transaction.risk_score)).scalar()
            return float(result) if result is not None else 0.0
        except Exception as e:
            return 0.0
    
    async def get_top_risky(self, limit: int = 10) -> List[Transaction]:
        """
        Get top N transactions ordered by risk_score DESC
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of transactions with id, tx_hash, risk_score, prediction, analyzed_at, sender_address
        """
        try:
            return self.db.query(Transaction).order_by(Transaction.risk_score.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_all(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent transactions ordered by analyzed_at DESC
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent transactions
        """
        try:
            return self.db.query(Transaction).order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_fraudulent(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent fraudulent transactions only
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent fraudulent transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'fraudulent').order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_normal(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent normal transactions only
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent normal transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'normal').order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    # Transaction CRUD Operations
    async def create(self, transaction_data: dict) -> Transaction:
        """
        Create a new transaction record
        
        Args:
            transaction_data: Dictionary with transaction fields
            
        Returns:
            Created Transaction object
        """
        try:
            transaction = Transaction(**transaction_data)
            self.db.add(transaction)
            self.db.commit()
            self.db.refresh(transaction)
            return transaction
        except Exception as e:
            self.db.rollback()
            raise e
    
    async def get_by_id(self, tx_id: int) -> Optional[Transaction]:
        """
        Get transaction by ID
        
        Args:
            tx_id: Transaction ID
            
        Returns:
            Transaction object or None
        """
        try:
            return self.db.query(Transaction).filter(Transaction.id == tx_id).first()
        except Exception as e:
            return None
    
    async def get_by_hash(self, tx_hash: str) -> Optional[Transaction]:
        """
        Get transaction by hash (for caching check)
        
        Args:
            tx_hash: Transaction hash
            
        Returns:
            Transaction object or None
        """
        try:
            return self.db.query(Transaction).filter(Transaction.tx_hash == tx_hash).first()
        except Exception as e:
            return None
    
    async def get_features(self, tx_id: int) -> Optional[dict]:
        """
        Get all 79 features for a transaction
        
        Args:
            tx_id: Transaction ID
            
        Returns:
            Features dictionary or None
        """
        try:
            transaction = self.db.query(Transaction).filter(Transaction.id == tx_id).first()
            return transaction.features if transaction else None
        except Exception as e:
            return None
    
    async def find_similar(self, tx_id: int, limit: int = 5) -> List[Transaction]:
        """
        Find similar transactions based on risk score and prediction
        
        Args:
            tx_id: Transaction ID to find similar to
            limit: Number of similar transactions to return
            
        Returns:
            List of similar transactions
        """
        try:
            # Get the reference transaction
            ref_tx = self.db.query(Transaction).filter(Transaction.id == tx_id).first()
            if not ref_tx:
                return []
            
            # Find transactions with similar risk score (±10 points) and same prediction
            risk_min = max(0, ref_tx.risk_score - 10)
            risk_max = min(100, ref_tx.risk_score + 10)
            
            similar = self.db.query(Transaction).filter(
                Transaction.id != tx_id,
                Transaction.prediction == ref_tx.prediction,
                Transaction.risk_score.between(risk_min, risk_max)
            ).order_by(Transaction.analyzed_at.desc()).limit(limit).all()
            
            return similar
        except Exception as e:
            return []
    
    # Batch Operations
    async def create_batch(self, batch_id: str, total_count: int, status: str):
        """
        Create a batch job record
        
        Args:
            batch_id: Unique batch identifier
            total_count: Total number of transactions in batch
            status: Initial status
        """
        try:
            batch = BatchJob(
                batch_id=batch_id,
                total_count=total_count,
                processed_count=0,
                failed_count=0,
                status=status,
                created_at=datetime.utcnow()
            )
            self.db.add(batch)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise e
    
    async def update_batch(self, batch_id: str, status: str, processed: int, failed: int):
        """
        Update batch job status
        
        Args:
            batch_id: Batch identifier
            status: New status
            processed: Number processed
            failed: Number failed
        """
        try:
            batch = self.db.query(BatchJob).filter(BatchJob.batch_id == batch_id).first()
            if batch:
                batch.status = status
                batch.processed_count = processed
                batch.failed_count = failed
                if status == "completed":
                    batch.completed_at = datetime.utcnow()
                self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise e
    
    async def get_batch_status(self, batch_id: str) -> Optional[dict]:
        """
        Get batch job status
        
        Args:
            batch_id: Batch identifier
            
        Returns:
            Batch status dictionary or None
        """
        try:
            batch = self.db.query(BatchJob).filter(BatchJob.batch_id == batch_id).first()
            if batch:
                return {
                    "batch_id": batch.batch_id,
                    "total_count": batch.total_count,
                    "processed_count": batch.processed_count,
                    "failed_count": batch.failed_count,
                    "status": batch.status,
                    "progress_percentage": (batch.processed_count / batch.total_count * 100) if batch.total_count > 0 else 0,
                    "created_at": batch.created_at,
                    "completed_at": batch.completed_at
                }
            return None
        except Exception as e:
            return None
    def __init__(self, db: Session):
        self.db = db
    
    async def count_total(self) -> int:
        """
        Count all transactions in database
        
        Returns:
            Total number of transactions
        """
        try:
            return self.db.query(Transaction).count()
        except Exception as e:
            # Handle error, perhaps log
            return 0
    
    async def count_fraudulent(self) -> int:
        """
        Count transactions where prediction == 'fraudulent'
        
        Returns:
            Number of fraudulent transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'fraudulent').count()
        except Exception as e:
            return 0
    
    async def get_average_risk_score(self) -> float:
        """
        Calculate average of all risk_score values
        
        Returns:
            Average risk score, 0.0 if no transactions
        """
        try:
            result = self.db.query(func.avg(Transaction.risk_score)).scalar()
            return float(result) if result is not None else 0.0
        except Exception as e:
            return 0.0
    
    async def get_top_risky(self, limit: int = 10) -> List[Transaction]:
        """
        Get top N transactions ordered by risk_score DESC
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of transactions with id, tx_hash, risk_score, prediction, analyzed_at, sender_address
        """
        try:
            return self.db.query(Transaction).order_by(Transaction.risk_score.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_all(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent transactions ordered by analyzed_at DESC
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent transactions
        """
        try:
            return self.db.query(Transaction).order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_fraudulent(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent fraudulent transactions only
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent fraudulent transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'fraudulent').order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
    
    async def get_recent_normal(self, limit: int = 50) -> List[Transaction]:
        """
        Get recent normal transactions only
        
        Args:
            limit: Number of transactions to return
            
        Returns:
            List of recent normal transactions
        """
        try:
            return self.db.query(Transaction).filter(Transaction.prediction == 'normal').order_by(Transaction.analyzed_at.desc()).limit(limit).all()
        except Exception as e:
            return []
