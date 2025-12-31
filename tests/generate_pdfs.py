"""
PDF Generator for Test Scenarios
Requires: pip install reportlab
"""

import os
import sys
from pathlib import Path

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
except ImportError:
    print("❌ ERROR: reportlab package not installed!")
    print("Install it with: pip install reportlab")
    sys.exit(1)


def create_pdf(filename, title, content_dict):
    """Create a PDF file with invoice content."""
    
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        
        # Create PDF document
        doc = SimpleDocTemplate(
            filename, 
            pagesize=letter,
            rightMargin=0.5*inch, 
            leftMargin=0.5*inch,
            topMargin=0.5*inch, 
            bottomMargin=0.5*inch
        )
        
        # Container for PDF elements
        elements = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f4788'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        normal_style = styles['Normal']
        
        # Add title
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 0.3*inch))
        
        # Create table from content_dict
        data = []
        for key, value in content_dict.items():
            label = str(key).replace('_', ' ').title()
            data.append([label, str(value)])
        
        # Create and style table
        table = Table(data, colWidths=[2.5*inch, 3.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8e8e8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add footer
        footer_text = "Thank you for your business!"
        elements.append(Paragraph(footer_text, normal_style))
        
        # Build PDF
        doc.build(elements)
        print(f"✅ Created: {filename}")
        return True
        
    except Exception as e:
        print(f"❌ Error creating {filename}: {str(e)}")
        return False


def main():
    """Generate all test PDF files."""
    
    print("\n" + "="*60)
    print("📄 GENERATING TEST PDF FILES")
    print("="*60 + "\n")
    
    pdfs = [
        {
            'path': 'tests/scenario_1/invoice_valid.pdf',
            'title': 'INVOICE DOCUMENT',
            'data': {
                'Vendor': 'TechSolutions Inc.',
                'Reference No': 'INV-12345',
                'Date': '2025-05-15',
                'Contact': 'support@techsolutions.com',
                'Description': 'Cloud Server Maintenance',
                'Total Due': '$5000.00'
            },
            'description': 'Valid Invoice - All Fields Present'
        },
        {
            'path': 'tests/scenario_2/invoice_no_id.pdf',
            'title': 'INVOICE DOCUMENT',
            'data': {
                'Vendor': 'TechSolutions Inc.',
                'Reference No': '[MISSING]',
                'Date': '2025-06-20',
                'Contact': 'billing@techsolutions.com',
                'Description': 'Database Optimization',
                'Total Due': '$3500.00'
            },
            'description': 'Missing Invoice ID'
        },
        {
            'path': 'tests/scenario_3/invoice_invalid_amount.pdf',
            'title': 'INVOICE DOCUMENT',
            'data': {
                'Vendor': 'TechSolutions Inc.',
                'Reference No': 'INV-98765',
                'Date': '2025-07-10',
                'Contact': 'support@techsolutions.com',
                'Description': 'Security Audit',
                'Total Due': 'FIVE THOUSAND DOLLARS'
            },
            'description': 'Invalid Amount Format'
        },
        {
            'path': 'tests/scenario_4/invoice_blurry.pdf',
            'title': 'INVOICE DOCUMENT',
            'data': {
                'Vendor': 'TechSolutions Inc.',
                'Reference No': 'INV-55555',
                'Date': '2025-08-05',
                'Contact': 'support@techsolutions.com',
                'Description': 'Network Upgrade',
                'Total Due': '$7500.00'
            },
            'description': 'Low OCR Confidence (Blurry Document)'
        }
    ]
    
    success_count = 0
    fail_count = 0
    
    for pdf_config in pdfs:
        print(f"\n📋 Generating: {pdf_config['description']}")
        print(f"   Path: {pdf_config['path']}")
        
        if create_pdf(pdf_config['path'], pdf_config['title'], pdf_config['data']):
            success_count += 1
        else:
            fail_count += 1
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"✅ Successfully created: {success_count} PDF files")
    print(f"❌ Failed: {fail_count} PDF files")
    print("="*60 + "\n")
    
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(main())