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
            "Nonce Pattern", "Value Anomaly", "Gas Efficiency", "Block Timing",
            "Network Congestion", "Address Age", "Behavioral Pattern",
            "Protocol Interaction", "Value Consistency", "Event Count",
            "Bridge Activity", "Mining Concentration", "Transaction Volume",
            "Address Similarity", "Contract Interaction", "Temporal Pattern",
            "Multi-chain Activity", "Staking Pattern", "Liquidity Event",
            "Approval Pattern", "Transfer Pattern", "Swap Event",
            "Uniswap Interaction", "Aave Protocol", "Compound Finance",
            "SushiSwap DEX", "Curve Finance", "Yearn Finance",
            "MakerDAO", "1inch DEX", "PancakeSwap", "Protocol Complexity"
        ]
        
        top_features = []
        for idx in top_indices[:min(top_n, len(feature_names))]:
            feature_name = feature_names[idx] if idx < len(feature_names) else f"Feature_{idx}"
            top_features.append({
                "name": feature_name,
                "value": float(features[idx]) if idx < len(features) else 0.0,
                "importance": float(feature_importance[idx]) * 100,  # Convert to percentage
                "importance_normalized": float(feature_importance[idx])
            })
        
        return top_features
