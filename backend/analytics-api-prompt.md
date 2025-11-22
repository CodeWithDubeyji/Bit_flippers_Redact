# ChainGuard Analytics API Implementation Prompt

## Overview

You are building a DeFi fraud detection system called **ChainGuard**. Generate complete, production-ready code for the Analytics API endpoints that provide historical data analysis, fraud trends, risk distribution, model performance metrics, and exportable reports.

---

## PROJECT CONTEXT

ChainGuard is a DeFi transaction fraud detection system that:
- Stores analyzed transaction results in PostgreSQL
- Provides time-series analysis of fraud patterns
- Calculates model performance metrics (precision, recall, F1, accuracy)
- Generates risk score distributions and feature importance rankings
- Exports analytics reports in PDF and CSV formats
- Displays historical fraud trends and statistics

**Important:** This is the analytics and reporting engine - users view historical patterns, model performance, and generate reports for compliance/auditing.

---

## FILE STRUCTURE

```
chainguard-backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── analytics.py          # IMPLEMENT THIS
│   ├── db/
│   │   └── repositories/
│   │       └── analytics_repo.py     # IMPLEMENT THIS
│   ├── schemas/
│   │   └── analytics.py              # IMPLEMENT THIS
│   └── utils/
│       └── report_generator.py       # IMPLEMENT THIS
```

---

## REQUIREMENTS

### 1. IMPLEMENT: app/db/repositories/analytics_repo.py

Create a repository class for analytics queries:

```python
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import List, Dict, Optional
from datetime import datetime, timedelta

from app.db.models import Transaction

class AnalyticsRepository:
    """Repository for analytics and reporting queries"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_fraud_trends(self, start_date: datetime) -> List[Dict]:
        """
        Get time-series fraud detection trends.
        
        Args:
            start_date: Start date for trend analysis
        
        Returns:
            List of dicts with date, total_count, fraud_count, fraud_rate
        """
        # Group by date, count total and fraudulent transactions
        # Calculate fraud_rate as percentage
        # Return ordered by date ASC
    
    async def get_risk_distribution(self, start_date: datetime) -> Dict[str, int]:
        """
        Get risk score distribution in bins.
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            Dict with bins as keys: {'0-20': count, '20-40': count, ...}
        """
        # Count transactions in each risk score range
        # Bins: 0-20, 20-40, 40-60, 60-80, 80-100
    
    async def get_top_fraud_features(self, start_date: datetime, top_n: int = 10) -> List[Dict]:
        """
        Get most common fraud indicators from top_features.
        
        Args:
            start_date: Start date for analysis
            top_n: Number of top features to return
        
        Returns:
            List of dicts with feature_name and frequency count
        """
        # Parse top_features JSON from fraudulent transactions
        # Count frequency of each feature
        # Return top N most common
    
    async def calculate_model_metrics(self, start_date: datetime) -> Dict:
        """
        Calculate model performance metrics.
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            Dict with precision, recall, f1_score, accuracy, confusion_matrix
        """
        # Note: This requires ground truth labels
        # For now, use prediction and confidence as proxy
        # Calculate TP, TN, FP, FN from high-confidence predictions
        # Return standard classification metrics
    
    async def get_summary(self, start_date: datetime) -> Dict:
        """
        Get overall dataset summary statistics.
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            Dict with total, fraudulent, avg_risk, most_active_day
        """
        # Count total transactions
        # Count fraudulent transactions
        # Calculate fraud percentage
        # Get average risk score
        # Find most active day (date with most transactions)
    
    async def get_hourly_distribution(self, start_date: datetime) -> List[Dict]:
        """
        Get transaction distribution by hour of day.
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            List of dicts with hour (0-23) and count
        """
        # Extract hour from analyzed_at timestamp
        # Group by hour and count transactions
    
    async def get_prediction_distribution(self, start_date: datetime) -> Dict[str, int]:
        """
        Get distribution of predictions (normal vs fraudulent).
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            Dict with 'normal' and 'fraudulent' counts
        """
        # Count by prediction field
    
    async def get_confidence_distribution(self, start_date: datetime) -> Dict:
        """
        Get model confidence distribution statistics.
        
        Args:
            start_date: Start date for analysis
        
        Returns:
            Dict with min, max, avg, median confidence scores
        """
        # Calculate confidence statistics
```

**Requirements:**
- Use SQLAlchemy ORM with aggregation functions (func.count, func.avg, etc.)
- Handle empty results gracefully (return 0, empty lists, etc.)
- Use proper date filtering with analyzed_at field
- Add error handling with try-except
- Use type hints and docstrings

---

### 2. IMPLEMENT: app/schemas/analytics.py

Create Pydantic response models for analytics:

```python
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, date

class TrendDataPoint(BaseModel):
    """Single data point in trend analysis"""
    date: date
    total_count: int
    fraud_count: int
    fraud_rate: float = Field(..., ge=0, le=100, description="Fraud rate as percentage")

class FraudTrendsResponse(BaseModel):
    """Fraud trends over time"""
    period: str
    start_date: datetime
    end_date: datetime
    data: List[TrendDataPoint]
    
    class Config:
        from_attributes = True

class RiskDistributionBin(BaseModel):
    """Single bin in risk distribution"""
    range: str  # e.g., "0-20"
    count: int
    percentage: float

class RiskDistributionResponse(BaseModel):
    """Risk score distribution"""
    period: str
    bins: List[RiskDistributionBin]
    total_transactions: int

class FeatureImportance(BaseModel):
    """Feature importance ranking"""
    feature_name: str
    frequency: int
    percentage: float

class FeatureImportanceResponse(BaseModel):
    """Top fraud indicators"""
    period: str
    top_features: List[FeatureImportance]

class ConfusionMatrix(BaseModel):
    """Confusion matrix for model evaluation"""
    true_negative: int
    false_positive: int
    false_negative: int
    true_positive: int

class ModelMetrics(BaseModel):
    """Model performance metrics"""
    precision: float = Field(..., ge=0, le=1)
    recall: float = Field(..., ge=0, le=1)
    f1_score: float = Field(..., ge=0, le=1)
    accuracy: float = Field(..., ge=0, le=1)

class ModelPerformanceResponse(BaseModel):
    """Model performance analysis"""
    period: str
    metrics: ModelMetrics
    confusion_matrix: ConfusionMatrix

class DatasetSummary(BaseModel):
    """Overall dataset statistics"""
    period: str
    total_transactions: int
    fraudulent_count: int
    normal_count: int
    fraud_percentage: float
    avg_risk_score: float
    most_active_day: Optional[date] = None
    date_range: str

class HourlyDistribution(BaseModel):
    """Transaction distribution by hour"""
    hour: int = Field(..., ge=0, le=23)
    count: int

class ExportResponse(BaseModel):
    """Response for analytics export"""
    file_name: str
    file_size_bytes: int
    format: str
    generated_at: datetime
    download_url: str
```

---

### 3. IMPLEMENT: app/utils/report_generator.py

Create report generation utility for PDF and CSV exports:

```python
from typing import Dict, Any
from datetime import datetime
from pathlib import Path
import json
import csv

# For PDF generation
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    from reportlab.lib import colors
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("⚠️  ReportLab not installed. PDF generation will be unavailable.")

class ReportGenerator:
    """Generate analytics reports in various formats"""
    
    def __init__(self, output_dir: str = "./reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    async def generate_analytics_report(
        self, 
        data: Dict[str, Any], 
        format: str = "pdf"
    ) -> str:
        """
        Generate analytics report.
        
        Args:
            data: Analytics data dictionary with trends, metrics, summary
            format: Output format ('pdf' or 'csv')
        
        Returns:
            Path to generated report file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if format == "pdf":
            return await self._generate_pdf_report(data, timestamp)
        elif format == "csv":
            return await self._generate_csv_report(data, timestamp)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    async def _generate_pdf_report(self, data: Dict, timestamp: str) -> str:
        """Generate PDF report using ReportLab"""
        if not REPORTLAB_AVAILABLE:
            raise RuntimeError("ReportLab not installed. Cannot generate PDF.")
        
        filename = f"analytics_report_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(str(filepath), pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a365d'),
            spaceAfter=30,
        )
        story.append(Paragraph("ChainGuard Analytics Report", title_style))
        story.append(Spacer(1, 0.2 * inch))
        
        # Summary section
        summary = data.get('summary', {})
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        
        summary_data = [
            ["Metric", "Value"],
            ["Total Transactions", str(summary.get('total', 0))],
            ["Fraudulent Detected", str(summary.get('fraudulent', 0))],
            ["Fraud Rate", f"{summary.get('fraud_percentage', 0):.2f}%"],
            ["Average Risk Score", f"{summary.get('avg_risk', 0):.2f}/100"],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 0.3 * inch))
        
        # Model Performance section
        metrics = data.get('metrics', {})
        if metrics:
            story.append(Paragraph("Model Performance", styles['Heading2']))
            
            metrics_data = [
                ["Metric", "Score"],
                ["Precision", f"{metrics.get('precision', 0):.4f}"],
                ["Recall", f"{metrics.get('recall', 0):.4f}"],
                ["F1-Score", f"{metrics.get('f1_score', 0):.4f}"],
                ["Accuracy", f"{metrics.get('accuracy', 0):.4f}"],
            ]
            
            metrics_table = Table(metrics_data, colWidths=[3*inch, 3*inch])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(metrics_table)
            story.append(Spacer(1, 0.3 * inch))
        
        # Top Features section
        features = data.get('features', [])
        if features:
            story.append(Paragraph("Top Fraud Indicators", styles['Heading2']))
            
            feature_data = [["Rank", "Feature", "Frequency"]]
            for idx, feature in enumerate(features[:10], 1):
                feature_data.append([
                    str(idx),
                    feature.get('name', 'Unknown'),
                    str(feature.get('frequency', 0))
                ])
            
            feature_table = Table(feature_data, colWidths=[1*inch, 3*inch, 2*inch])
            feature_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(feature_table)
        
        # Footer
        story.append(Spacer(1, 0.5 * inch))
        footer_text = f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by ChainGuard"
        story.append(Paragraph(footer_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        return str(filepath)
    
    async def _generate_csv_report(self, data: Dict, timestamp: str) -> str:
        """Generate CSV report"""
        filename = f"analytics_report_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            
            # Summary section
            writer.writerow(["ANALYTICS SUMMARY"])
            writer.writerow([])
            
            summary = data.get('summary', {})
            writer.writerow(["Metric", "Value"])
            writer.writerow(["Total Transactions", summary.get('total', 0)])
            writer.writerow(["Fraudulent Detected", summary.get('fraudulent', 0)])
            writer.writerow(["Fraud Rate", f"{summary.get('fraud_percentage', 0):.2f}%"])
            writer.writerow(["Average Risk Score", f"{summary.get('avg_risk', 0):.2f}"])
            writer.writerow([])
            
            # Model metrics
            writer.writerow(["MODEL PERFORMANCE"])
            writer.writerow([])
            
            metrics = data.get('metrics', {})
            if metrics:
                writer.writerow(["Metric", "Score"])
                writer.writerow(["Precision", f"{metrics.get('precision', 0):.4f}"])
                writer.writerow(["Recall", f"{metrics.get('recall', 0):.4f}"])
                writer.writerow(["F1-Score", f"{metrics.get('f1_score', 0):.4f}"])
                writer.writerow(["Accuracy", f"{metrics.get('accuracy', 0):.4f}"])
                writer.writerow([])
            
            # Trends
            writer.writerow(["FRAUD TRENDS"])
            writer.writerow([])
            
            trends = data.get('trends', [])
            if trends:
                writer.writerow(["Date", "Total Count", "Fraud Count", "Fraud Rate (%)"])
                for trend in trends:
                    writer.writerow([
                        trend.get('date', ''),
                        trend.get('total_count', 0),
                        trend.get('fraud_count', 0),
                        f"{trend.get('fraud_rate', 0):.2f}"
                    ])
                writer.writerow([])
            
            # Top features
            writer.writerow(["TOP FRAUD INDICATORS"])
            writer.writerow([])
            
            features = data.get('features', [])
            if features:
                writer.writerow(["Rank", "Feature", "Frequency"])
                for idx, feature in enumerate(features[:10], 1):
                    writer.writerow([
                        idx,
                        feature.get('name', 'Unknown'),
                        feature.get('frequency', 0)
                    ])
        
        return str(filepath)
```

---

### 4. IMPLEMENT: app/api/v1/analytics.py

Create FastAPI router with analytics endpoints:

```python
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
from pathlib import Path

from app.db.database import get_db
from app.db.repositories.analytics_repo import AnalyticsRepository
from app.schemas.analytics import (
    FraudTrendsResponse,
    RiskDistributionResponse,
    FeatureImportanceResponse,
    ModelPerformanceResponse,
    DatasetSummary,
    ExportResponse,
    TrendDataPoint,
    RiskDistributionBin,
    FeatureImportance,
    ModelMetrics,
    ConfusionMatrix
)
from app.utils.report_generator import ReportGenerator
from app.utils.logger import setup_logger

router = APIRouter()
logger = setup_logger()

@router.get("/trends", response_model=FraudTrendsResponse)
async def get_fraud_trends(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """
    Get time-series fraud detection trends.
    
    Args:
        days: Number of days to look back (1-365, default 30)
    
    Returns:
        FraudTrendsResponse with daily fraud rates
    """
    try:
        repo = AnalyticsRepository(db)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        trends_data = await repo.get_fraud_trends(start_date)
        
        # Convert to Pydantic models
        data_points = [
            TrendDataPoint(
                date=point['date'],
                total_count=point['total_count'],
                fraud_count=point['fraud_count'],
                fraud_rate=point['fraud_rate']
            )
            for point in trends_data
        ]
        
        return FraudTrendsResponse(
            period=f"last_{days}_days",
            start_date=start_date,
            end_date=datetime.utcnow(),
            data=data_points
        )
        
    except Exception as e:
        logger.error(f"Error fetching fraud trends: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch trends: {str(e)}")

@router.get("/risk-distribution", response_model=RiskDistributionResponse)
async def get_risk_distribution(
    days: int = Query(30, ge=1, le=365, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """
    Get risk score distribution histogram.
    
    Args:
        days: Number of days to look back (1-365, default 30)
    
    Returns:
        RiskDistributionResponse with binned risk scores
    """
    try:
        repo = AnalyticsRepository(db)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        distribution = await repo.get_risk_distribution(start_date)
        
        # Calculate total and percentages
        total = sum(distribution.values())
        
        bins = [
            RiskDistributionBin(
                range=bin_range,
                count=count,
                percentage=round((count / total * 100) if total > 0 else 0, 2)
            )
            for bin_range, count in [
                ("0-20", distribution.get("0-20", 0)),
                ("20-40", distribution.get("20-40", 0)),
                ("40-60", distribution.get("40-60", 0)),
                ("60-80", distribution.get("60-80", 0)),
                ("80-100", distribution.get("80-100", 0))
            ]
        ]
        
        return RiskDistributionResponse(
            period=f"last_{days}_days",
            bins=bins,
            total_transactions=total
        )
        
    except Exception as e:
        logger.error(f"Error fetching risk distribution: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch distribution: {str(e)}")

@router.get("/feature-importance", response_model=FeatureImportanceResponse)
async def get_feature_importance(
    days: int = Query(30, ge=1, le=365),
    top_n: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    Get most common fraud indicators.
    
    Args:
        days: Number of days to look back
        top_n: Number of top features to return (1-50, default 10)
    
    Returns:
        FeatureImportanceResponse with ranked features
    """
    try:
        repo = AnalyticsRepository(db)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        features_data = await repo.get_top_fraud_features(start_date, top_n)
        
        # Calculate total for percentages
        total = sum(f['frequency'] for f in features_data)
        
        features = [
            FeatureImportance(
                feature_name=f['name'],
                frequency=f['frequency'],
                percentage=round((f['frequency'] / total * 100) if total > 0 else 0, 2)
            )
            for f in features_data
        ]
        
        return FeatureImportanceResponse(
            period=f"last_{days}_days",
            top_features=features
        )
        
    except Exception as e:
        logger.error(f"Error fetching feature importance: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch features: {str(e)}")

@router.get("/model-performance", response_model=ModelPerformanceResponse)
async def get_model_performance(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get model performance metrics.
    
    Args:
        days: Number of days to look back
    
    Returns:
        ModelPerformanceResponse with precision, recall, F1, accuracy
    """
    try:
        repo = AnalyticsRepository(db)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        metrics_data = await repo.calculate_model_metrics(start_date)
        
        return ModelPerformanceResponse(
            period=f"last_{days}_days",
            metrics=ModelMetrics(
                precision=metrics_data['precision'],
                recall=metrics_data['recall'],
                f1_score=metrics_data['f1_score'],
                accuracy=metrics_data['accuracy']
            ),
            confusion_matrix=ConfusionMatrix(
                true_negative=metrics_data['confusion_matrix']['tn'],
                false_positive=metrics_data['confusion_matrix']['fp'],
                false_negative=metrics_data['confusion_matrix']['fn'],
                true_positive=metrics_data['confusion_matrix']['tp']
            )
        )
        
    except Exception as e:
        logger.error(f"Error calculating model metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate metrics: {str(e)}")

@router.get("/summary", response_model=DatasetSummary)
async def get_dataset_summary(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Get overall dataset summary statistics.
    
    Args:
        days: Number of days to look back
    
    Returns:
        DatasetSummary with comprehensive statistics
    """
    try:
        repo = AnalyticsRepository(db)
        
        start_date = datetime.utcnow() - timedelta(days=days)
        summary_data = await repo.get_summary(start_date)
        
        return DatasetSummary(
            period=f"last_{days}_days",
            total_transactions=summary_data['total'],
            fraudulent_count=summary_data['fraudulent'],
            normal_count=summary_data['total'] - summary_data['fraudulent'],
            fraud_percentage=summary_data['fraud_percentage'],
            avg_risk_score=summary_data['avg_risk'],
            most_active_day=summary_data.get('most_active_day'),
            date_range=f"{start_date.strftime('%Y-%m-%d')} to {datetime.utcnow().strftime('%Y-%m-%d')}"
        )
        
    except Exception as e:
        logger.error(f"Error fetching summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch summary: {str(e)}")

@router.post("/export", response_model=ExportResponse)
async def export_analytics(
    format: str = Query("pdf", regex="^(pdf|csv)$"),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db)
):
    """
    Generate and download analytics report.
    
    Args:
        format: Output format - 'pdf' or 'csv'
        days: Number of days to include in report
    
    Returns:
        ExportResponse with file details
    """
    try:
        repo = AnalyticsRepository(db)
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Gather all analytics data
        data = {
            "trends": await repo.get_fraud_trends(start_date),
            "distribution": await repo.get_risk_distribution(start_date),
            "features": await repo.get_top_fraud_features(start_date, 10),
            "metrics": await repo.calculate_model_metrics(start_date),
            "summary": await repo.get_summary(start_date)
        }
        
        # Generate report
        generator = ReportGenerator()
        report_path = await generator.generate_analytics_report(data, format=format)
        
        # Get file info
        file_path = Path(report_path)
        file_size = file_path.stat().st_size
        
        return ExportResponse(
            file_name=file_path.name,
            file_size_bytes=file_size,
            format=format,
            generated_at=datetime.utcnow(),
            download_url=f"/api/v1/analytics/download/{file_path.name}"
        )
        
    except Exception as e:
        logger.error(f"Error exporting analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")

@router.get("/download/{filename}")
async def download_report(filename: str):
    """
    Download generated report file.
    
    Args:
        filename: Name of the report file
    
    Returns:
        FileResponse with the report
    """
    try:
        report_path = Path("./reports") / filename
        
        if not report_path.exists():
            raise HTTPException(status_code=404, detail="Report file not found")
        
        # Determine media type
        if filename.endswith('.pdf'):
            media_type = "application/pdf"
        elif filename.endswith('.csv'):
            media_type = "text/csv"
        else:
            media_type = "application/octet-stream"
        
        return FileResponse(
            path=str(report_path),
            filename=filename,
            media_type=media_type
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading report: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")
```

---

## OUTPUT REQUIREMENTS

Generate complete, executable code for:

1. **app/db/repositories/analytics_repo.py** (full implementation)
2. **app/schemas/analytics.py** (full implementation)
3. **app/utils/report_generator.py** (full implementation)
4. **app/api/v1/analytics.py** (full implementation)

---

## CODE QUALITY STANDARDS

✅ Use Python 3.10+ features (type hints, pattern matching if applicable)  
✅ Follow PEP 8 style guide  
✅ Add comprehensive docstrings (Google style)  
✅ Include error handling with try-except blocks  
✅ Use async/await properly  
✅ Add input validation (Query parameters with constraints)  
✅ Make code production-ready (no TODOs, no placeholders)  
✅ Include proper logging throughout  
✅ Handle edge cases (empty data, division by zero, etc.)

---

## TESTING EXAMPLE

```bash
# Get fraud trends for last 30 days
curl "http://localhost:8000/api/v1/analytics/trends?days=30"

# Expected response:
{
  "period": "last_30_days",
  "start_date": "2025-10-23T19:00:00",
  "end_date": "2025-11-22T19:00:00",
  "data": [
    {
      "date": "2025-10-23",
      "total_count": 45,
      "fraud_count": 3,
      "fraud_rate": 6.67
    },
    ...
  ]
}

# Get risk distribution
curl "http://localhost:8000/api/v1/analytics/risk-distribution?days=30"

# Get top fraud indicators
curl "http://localhost:8000/api/v1/analytics/feature-importance?days=30&top_n=10"

# Get model performance metrics
curl "http://localhost:8000/api/v1/analytics/model-performance?days=30"

# Get dataset summary
curl "http://localhost:8000/api/v1/analytics/summary?days=30"

# Export analytics report as PDF
curl -X POST "http://localhost:8000/api/v1/analytics/export?format=pdf&days=30"

# Expected response:
{
  "file_name": "analytics_report_20251122_190000.pdf",
  "file_size_bytes": 45678,
  "format": "pdf",
  "generated_at": "2025-11-22T19:00:00",
  "download_url": "/api/v1/analytics/download/analytics_report_20251122_190000.pdf"
}

# Download the report
curl "http://localhost:8000/api/v1/analytics/download/analytics_report_20251122_190000.pdf" \
  -o analytics_report.pdf
```

---

## ADDITIONAL CONTEXT

- **Database Aggregation:** Use SQLAlchemy func.count(), func.avg(), func.date() for efficient queries
- **Date Handling:** Always use UTC timezone for consistency
- **PDF Generation:** Uses ReportLab library (optional dependency, graceful fallback)
- **CSV Generation:** Uses Python's built-in csv module
- **File Storage:** Reports stored in `./reports` directory
- **Performance:** Analytics queries should complete in <2 seconds
- **Edge Cases:** Handle empty datasets, division by zero, missing data gracefully

---

## DELIVERABLES

Generate the complete implementation for all 4 files with production-ready code that:
- Performs complex SQL aggregations for analytics
- Calculates model performance metrics (precision, recall, F1, accuracy)
- Generates time-series fraud trends
- Creates risk score distributions
- Ranks feature importance
- Exports PDF and CSV reports
- Handles edge cases and empty data
- Includes comprehensive error handling
- Has proper logging and monitoring

Now generate the complete implementation.
