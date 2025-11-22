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
