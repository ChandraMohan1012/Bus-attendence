"""
Report Service
Handles report generation for attendance data
"""

import logging
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import csv
from io import StringIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_LEFT

logger = logging.getLogger(__name__)


class ReportService:
    """Service for generating attendance reports"""
    
    @staticmethod
    def generate_csv_report(data: List[Dict], columns: List[str]) -> str:
        """
        Generate CSV report from data
        
        Args:
            data: List of dictionaries containing report data
            columns: List of column names
            
        Returns:
            CSV content as string
        """
        try:
            output = StringIO()
            writer = csv.DictWriter(output, fieldnames=columns)
            
            # Write header
            writer.writeheader()
            
            # Write data rows
            for row in data:
                # Filter only the required columns
                filtered_row = {col: row.get(col, '') for col in columns}
                writer.writerow(filtered_row)
            
            csv_content = output.getvalue()
            output.close()
            
            logger.info(f"CSV report generated: {len(data)} rows")
            return csv_content
            
        except Exception as e:
            logger.error(f"CSV generation error: {e}")
            raise
    
    @staticmethod
    def generate_pdf_report(title: str, data: List[Dict], columns: List[Dict], 
                          summary: Optional[Dict] = None) -> bytes:
        """
        Generate PDF report from data
        
        Args:
            title: Report title
            data: List of dictionaries containing report data
            columns: List of column definitions [{'key': 'name', 'label': 'Name'}]
            summary: Optional summary statistics
            
        Returns:
            PDF content as bytes
        """
        try:
            from io import BytesIO
            buffer = BytesIO()
            
            # Create PDF document
            doc = SimpleDocTemplate(buffer, pagesize=A4, 
                                  topMargin=0.5*inch, bottomMargin=0.5*inch)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#1a73e8'),
                spaceAfter=12,
                alignment=TA_CENTER
            )
            
            subtitle_style = ParagraphStyle(
                'CustomSubtitle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.grey,
                spaceAfter=20,
                alignment=TA_CENTER
            )
            
            # Add title
            elements.append(Paragraph(title, title_style))
            elements.append(Paragraph(
                f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", 
                subtitle_style
            ))
            
            # Add summary if provided
            if summary:
                summary_data = []
                for key, value in summary.items():
                    summary_data.append([str(key).replace('_', ' ').title(), str(value)])
                
                summary_table = Table(summary_data, colWidths=[2.5*inch, 2*inch])
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f0f0f0')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                ]))
                
                elements.append(summary_table)
                elements.append(Spacer(1, 0.3*inch))
            
            # Prepare table data
            table_data = []
            
            # Header row
            header_row = [col['label'] for col in columns]
            table_data.append(header_row)
            
            # Data rows
            for row in data:
                table_row = [str(row.get(col['key'], '')) for col in columns]
                table_data.append(table_row)
            
            # Calculate column widths dynamically
            page_width = A4[0] - (2 * 0.5 * inch)
            col_width = page_width / len(columns)
            col_widths = [col_width] * len(columns)
            
            # Create table
            table = Table(table_data, colWidths=col_widths, repeatRows=1)
            
            # Table styling
            table_style = TableStyle([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                
                # Data rows styling
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                
                # Alternating row colors
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
                
                # Grid
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#1a73e8'))
            ])
            
            table.setStyle(table_style)
            elements.append(table)
            
            # Add footer
            elements.append(Spacer(1, 0.3*inch))
            footer_text = f"Smart Bus Attendance System | Total Records: {len(data)}"
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
            elements.append(Paragraph(footer_text, footer_style))
            
            # Build PDF
            doc.build(elements)
            
            pdf_content = buffer.getvalue()
            buffer.close()
            
            logger.info(f"PDF report generated: {len(data)} rows")
            return pdf_content
            
        except Exception as e:
            logger.error(f"PDF generation error: {e}")
            raise
    
    @staticmethod
    def format_attendance_data(attendance_records: List[Dict]) -> List[Dict]:
        """
        Format attendance records for reporting
        
        Args:
            attendance_records: List of attendance records from database
            
        Returns:
            Formatted list of dictionaries
        """
        formatted_data = []
        
        for record in attendance_records:
            # Handle date formatting
            attendance_date = record.get('attendance_date')
            if isinstance(attendance_date, (date, datetime)):
                date_str = attendance_date.strftime('%Y-%m-%d')
            else:
                date_str = str(attendance_date)
            
            # Handle time formatting
            attendance_time = record.get('attendance_time')
            if isinstance(attendance_time, datetime):
                time_str = attendance_time.strftime('%H:%M:%S')
            else:
                time_str = str(attendance_time) if attendance_time else 'N/A'
            
            formatted_data.append({
                'student_id': record.get('student_id', ''),
                'student_name': record.get('student_name', 'N/A'),
                'date': date_str,
                'time': time_str,
                'status': record.get('status', 'unknown').title(),
                'bus_route': record.get('bus_route', 'N/A'),
                'department': record.get('department', 'N/A'),
                'marked_by': record.get('marked_by', 'system')
            })
        
        return formatted_data
    
    @staticmethod
    def calculate_summary(attendance_records: List[Dict]) -> Dict:
        """
        Calculate summary statistics from attendance records
        
        Args:
            attendance_records: List of attendance records
            
        Returns:
            Dictionary with summary statistics
        """
        total = len(attendance_records)
        present = sum(1 for r in attendance_records if r.get('status') == 'present')
        absent = sum(1 for r in attendance_records if r.get('status') == 'absent')
        
        attendance_rate = round((present / total * 100), 2) if total > 0 else 0
        
        return {
            'Total Students': total,
            'Present': present,
            'Absent': absent,
            'Attendance Rate': f"{attendance_rate}%"
        }


# Singleton instance
_report_service = None

def get_report_service() -> ReportService:
    """Get report service singleton instance"""
    global _report_service
    if _report_service is None:
        _report_service = ReportService()
    return _report_service
