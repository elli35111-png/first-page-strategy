#!/usr/bin/env python3
"""
Invoice Generator for First Page Strategy
Generates simple PDF invoices for client billing.
"""

import os
import sys
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import subprocess

# Try to use reportlab for PDF generation, fallback to text if not available
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.colors import HexColor
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    from reportlab.lib.enums import TA_RIGHT, TA_CENTER
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False

# Brand colors
NAVY = '#1a365d'
GOLD = '#d69e2e'
WHITE = '#ffffff'
GRAY = '#718096'
LIGHT_GRAY = '#f7fafc'

# Company info
COMPANY_INFO = {
    'name': 'First Page Strategy',
    'address': '123 Success Avenue, Suite 100',
    'city_state_zip': 'New York, NY 10001',
    'email': 'billing@firstpagestrategy.com',
    'phone': '(555) 123-4567',
    'website': 'www.firstpagestrategy.com'
}

# Plan pricing
PLAN_PRICING = {
    'starter': {
        'name': 'Starter Plan',
        'description': 'Professional Presence Package',
        'monthly_rate': 997.00,
        'features': [
            '2 LinkedIn ghostwritten posts/month',
            '1 SEO article/month',
            'Basic reputation monitoring',
            'Monthly strategy call',
            'Email support'
        ]
    },
    'professional': {
        'name': 'Professional Plan',
        'description': 'Market Dominance Package',
        'monthly_rate': 1997.00,
        'features': [
            '6 LinkedIn ghostwritten posts/month',
            '2 SEO articles/month',
            'Full reputation monitoring',
            'Bi-weekly strategy calls',
            'Priority email & phone support',
            'Content calendar management',
            'Competitor analysis'
        ]
    },
    'enterprise': {
        'name': 'Enterprise Plan',
        'description': 'Full-Service Reputation Management',
        'monthly_rate': 4997.00,
        'features': [
            '12 LinkedIn ghostwritten posts/month',
            '4 SEO articles/month',
            'Comprehensive reputation suite',
            'Weekly strategy sessions',
            'Dedicated account manager',
            'Social media management',
            'Crisis management support',
            'Custom content strategy'
        ]
    }
}


class InvoiceGenerator:
    """Generates invoices for First Page Strategy clients."""
    
    def __init__(self, output_dir: str = './invoices'):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def generate_invoice_number(self) -> str:
        """Generate a unique invoice number."""
        date_str = datetime.now().strftime('%Y%m%d')
        random_suffix = str(datetime.now().microsecond)[:4]
        return f"FPS-{date_str}-{random_suffix}"
    
    def calculate_due_date(self, days: int = 30) -> str:
        """Calculate due date from today."""
        due = datetime.now() + timedelta(days=days)
        return due.strftime('%B %d, %Y')
    
    def format_currency(self, amount: float) -> str:
        """Format amount as USD currency."""
        return f"${amount:,.2f}"
    
    def get_next_invoice_date(self, billing_day: int = 1) -> str:
        """Get the next billing date."""
        today = datetime.now()
        if today.day >= billing_day:
            # Next month's billing day
            if today.month == 12:
                next_date = datetime(today.year + 1, 1, billing_day)
            else:
                next_date = datetime(today.year, today.month + 1, billing_day)
        else:
            next_date = datetime(today.year, today.month, billing_day)
        return next_date.strftime('%B %d, %Y')
    
    def generate_text_invoice(self, client_info: Dict, plan_type: str = 'professional',
                               invoice_date: Optional[str] = None,
                               period_start: Optional[str] = None,
                               period_end: Optional[str] = None) -> str:
        """Generate a plain text invoice (fallback if reportlab unavailable)."""
        
        if invoice_date is None:
            invoice_date = datetime.now().strftime('%B %d, %Y')
        
        if period_start is None:
            period_start = datetime.now().strftime('%B %d, %Y')
        
        if period_end is None:
            period_end = (datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')
        
        invoice_number = self.generate_invoice_number()
        due_date = self.calculate_due_date()
        plan = PLAN_PRICING.get(plan_type, PLAN_PRICING['professional'])
        
        lines = [
            "=" * 60,
            "FIRST PAGE STRATEGY",
            "Professional Reputation Content Services",
            "=" * 60,
            "",
            f"Invoice Number: {invoice_number}",
            f"Invoice Date: {invoice_date}",
            f"Due Date: {due_date}",
            "",
            "-" * 40,
            "BILL TO:",
            "-" * 40,
            client_info.get('name', 'Client Name'),
            client_info.get('company', ''),
            client_info.get('address', ''),
            client_info.get('city_state_zip', ''),
            client_info.get('email', ''),
            "",
            "-" * 40,
            "BILLING PERIOD:",
            "-" * 40,
            f"Start Date: {period_start}",
            f"End Date: {period_end}",
            "",
            "-" * 40,
            "SERVICES:",
            "-" * 40,
            f"Plan: {plan['name']}",
            f"Description: {plan['description']}",
            "",
        ]
        
        # Calculate subtotal (monthly rate)
        subtotal = plan['monthly_rate']
        tax = 0.00
        total = subtotal + tax
        
        lines.extend([
            f"Monthly Subscription: {self.format_currency(subtotal)}",
            f"Tax (0%): {self.format_currency(tax)}",
            "",
            "=" * 40,
            f"TOTAL DUE: {self.format_currency(total)}",
            "=" * 40,
            "",
            "PAYMENT TERMS: Net 30",
            "",
            "-" * 40,
            "SERVICE FEATURES INCLUDED:",
            "-" * 40,
        ])
        
        for feature in plan['features']:
            lines.append(f"  • {feature}")
        
        lines.extend([
            "",
            "-" * 40,
            "GENERAL TERMS:",
            "-" * 40,
            "• Payment is due within 30 days of invoice date.",
            "• Accepted payment methods: Bank transfer, Credit card",
            "• For billing inquiries: billing@firstpagestrategy.com",
            "",
            "Thank you for your business!",
            "",
            "First Page Strategy",
            "www.firstpagestrategy.com",
        ])
        
        return '\n'.join(lines)
    
    def save_text_invoice(self, client_info: Dict, plan_type: str = 'professional',
                          filename: Optional[str] = None) -> str:
        """Save a text invoice to file."""
        
        if filename is None:
            invoice_number = self.generate_invoice_number()
            filename = f"invoice_{invoice_number.replace('-', '_')}.txt"
        
        filepath = os.path.join(self.output_dir, filename)
        content = self.generate_text_invoice(client_info, plan_type)
        
        with open(filepath, 'w') as f:
            f.write(content)
        
        return filepath
    
    def generate_pdf_invoice(self, client_info: Dict, plan_type: str = 'professional',
                              invoice_date: Optional[str] = None,
                              period_start: Optional[str] = None,
                              period_end: Optional[str] = None) -> str:
        """Generate a PDF invoice using reportlab."""
        
        if not HAS_REPORTLAB:
            print("reportlab not installed. Install with: pip install reportlab")
            return self.save_text_invoice(client_info, plan_type)
        
        if invoice_date is None:
            invoice_date = datetime.now().strftime('%B %d, %Y')
        
        if period_start is None:
            period_start = datetime.now().strftime('%B %d, %Y')
        
        if period_end is None:
            period_end = (datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')
        
        invoice_number = self.generate_invoice_number()
        due_date = self.calculate_due_date()
        plan = PLAN_PRICING.get(plan_type, PLAN_PRICING['professional'])
        
        # Create filename
        filename = f"invoice_{invoice_number.replace('-', '_')}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(filepath, pagesize=letter, 
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=72)
        
        # Styles
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(
            'Title',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=HexColor(NAVY),
            spaceAfter=6,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontSize=10,
            textColor=HexColor(GRAY),
            spaceAfter=20,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'Heading',
            parent=styles['Heading2'],
            fontSize=12,
            textColor=HexColor(NAVY),
            spaceBefore=15,
            spaceAfter=8,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'Normal',
            parent=styles['Normal'],
            fontSize=10,
            textColor=HexColor('#2d3748'),
            spaceAfter=6
        )
        
        right_align = ParagraphStyle(
            'RightAlign',
            parent=styles['Normal'],
            fontSize=10,
            textColor=HexColor('#2d3748'),
            alignment=TA_RIGHT
        )
        
        gold_style = ParagraphStyle(
            'Gold',
            parent=styles['Normal'],
            fontSize=14,
            textColor=HexColor(GOLD),
            fontName='Helvetica-Bold',
            alignment=TA_RIGHT
        )
        
        # Build content
        elements = []
        
        # Header
        elements.append(Paragraph("First Page Strategy", title_style))
        elements.append(Paragraph("Professional Reputation Content Services", subtitle_style))
        elements.append(HRFlowable(width="100%", thickness=2, color=HexColor(GOLD), spaceAfter=20))
        
        # Invoice info table
        invoice_info = [
            [Paragraph("<b>Invoice Number:</b>", normal_style), 
             Paragraph(invoice_number, normal_style),
             Paragraph("<b>Invoice Date:</b>", normal_style),
             Paragraph(invoice_date, normal_style)],
            [Paragraph("<b>Due Date:</b>", normal_style),
             Paragraph(due_date, normal_style),
             Paragraph("<b>Billing Period:</b>", normal_style),
             Paragraph(f"{period_start} - {period_end}", normal_style)]
        ]
        
        info_table = Table(invoice_info, colWidths=[1.2*inch, 2*inch, 1.2*inch, 2*inch])
        info_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        elements.append(info_table)
        elements.append(Spacer(1, 20))
        
        # Bill To section
        elements.append(Paragraph("Bill To:", heading_style))
        bill_to_text = f"""
        {client_info.get('name', 'Client Name')}<br/>
        {client_info.get('company', '')}<br/>
        {client_info.get('address', '')}<br/>
        {client_info.get('city_state_zip', '')}<br/>
        {client_info.get('email', '')}
        """
        elements.append(Paragraph(bill_to_text, normal_style))
        elements.append(Spacer(1, 20))
        
        # Services table
        elements.append(Paragraph("Services:", heading_style))
        
        plan_items = [[
            Paragraph("<b>Description</b>", normal_style),
            Paragraph("<b>Amount</b>", right_align)
        ]]
        
        subtotal = plan['monthly_rate']
        plan_items.append([
            f"{plan['name']} - {plan['description']}",
            self.format_currency(subtotal)
        ])
        
        plan_items.append([
            "Subtotal",
            self.format_currency(subtotal)
        ])
        
        plan_items.append([
            "Tax (0%)",
            "$0.00"
        ])
        
        plan_items.append([
            Paragraph("<b>Total Due</b>", normal_style),
            Paragraph(f"<b>{self.format_currency(subtotal)}</b>", gold_style)
        ])
        
        services_table = Table(plan_items, colWidths=[4.5*inch, 1.5*inch])
        services_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor(LIGHT_GRAY)),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor(NAVY)),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), HexColor(LIGHT_GRAY)),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -2), 0.5, HexColor('#e2e8f0')),
            ('LINEABOVE', (0, -1), (-1, -1), 1, HexColor(NAVY)),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
            ('TOPPADDING', (0, -1), (-1, -1), 12),
        ]))
        elements.append(services_table)
        elements.append(Spacer(1, 30))
        
        # Features included
        elements.append(Paragraph("Service Features Included:", heading_style))
        for feature in plan['features']:
            elements.append(Paragraph(f"• {feature}", normal_style))
        elements.append(Spacer(1, 20))
        
        # Terms
        elements.append(HRFlowable(width="100%", thickness=1, color=HexColor('#e2e8f0'), spaceAfter=10))
        elements.append(Paragraph("Payment Terms: Net 30", normal_style))
        elements.append(Paragraph("Accepted payment methods: Bank transfer, Credit card", normal_style))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("For billing inquiries: billing@firstpagestrategy.com", normal_style))
        
        # Footer
        elements.append(Spacer(1, 30))
        elements.append(HRFlowable(width="100%", thickness=2, color=HexColor(GOLD), spaceAfter=10))
        elements.append(Paragraph("Thank you for your business!", ParagraphStyle(
            'Thanks',
            parent=styles['Normal'],
            fontSize=11,
            textColor=HexColor(NAVY),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )))
        elements.append(Paragraph("www.firstpagestrategy.com", subtitle_style))
        
        # Build PDF
        doc.build(elements)
        
        return filepath


def main():
    """CLI for generating invoices."""
    
    if len(sys.argv) < 2:
        print("Usage: python invoice.py <client_name> [plan_type] [output_format]")
        print("")
        print("Arguments:")
        print("  client_name    - Client or company name (required)")
        print("  plan_type      - starter, professional, or enterprise (default: professional)")
        print("  output_format  - text or pdf (default: pdf if reportlab available, else text)")
        print("")
        print("Examples:")
        print("  python invoice.py 'Acme Corporation'")
        print("  python invoice.py 'John Smith' starter text")
        print("  python invoice.py 'Big Tech Inc' enterprise pdf")
        sys.exit(1)
    
    client_name = sys.argv[1]
    plan_type = sys.argv[2] if len(sys.argv) > 2 else 'professional'
    output_format = sys.argv[3] if len(sys.argv) > 3 else ('pdf' if HAS_REPORTLAB else 'text')
    
    if plan_type not in PLAN_PRICING:
        print(f"Error: Unknown plan type '{plan_type}'")
        print(f"Available plans: {', '.join(PLAN_PRICING.keys())}")
        sys.exit(1)
    
    # Sample client info (in production, this would come from a database or CRM)
    client_info = {
        'name': client_name,
        'company': '',
        'address': '',
        'city_state_zip': '',
        'email': ''
    }
    
    generator = InvoiceGenerator()
    
    if output_format == 'pdf':
        filepath = generator.generate_pdf_invoice(client_info, plan_type)
        print(f"PDF invoice generated: {filepath}")
    else:
        filepath = generator.save_text_invoice(client_info, plan_type)
        print(f"Text invoice generated: {filepath}")
        print("\n--- INVOICE CONTENT ---")
        with open(filepath, 'r') as f:
            print(f.read())


if __name__ == '__main__':
    main()
