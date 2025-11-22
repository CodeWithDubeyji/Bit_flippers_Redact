import logging
from datetime import datetime

def setup_logger(name: str = "chainguard") -> logging.Logger:
    """
    Setup structured logger for ChainGuard
    
    Format: [TIMESTAMP] [LEVEL] [MODULE] Message
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    log_filename = f"logs/chainguard_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_filename)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

def log_transaction_analysis(logger: logging.Logger, tx_hash: str, risk_score: float, prediction: str):
    """Log transaction analysis result"""
    logger.info(f"Transaction {tx_hash}: risk_score={risk_score:.2f}, prediction={prediction}")

def log_api_request(logger: logging.Logger, endpoint: str, method: str, status_code: int):
    """Log API request"""
    logger.info(f"API {method} {endpoint} - Status: {status_code}")

def log_error(logger: logging.Logger, error: Exception, context: dict = None):
    """Log error with context"""
    context_str = f" Context: {context}" if context else ""
    logger.error(f"Error: {str(error)}{context_str}")