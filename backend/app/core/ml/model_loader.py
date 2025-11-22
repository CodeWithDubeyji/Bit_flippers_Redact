import pickle
import torch
from pathlib import Path
from typing import Optional, Dict
import numpy as np

class ModelLoader:
    """Load and manage ML models"""
    
    def __init__(self, model_path: str = "/models"):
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
