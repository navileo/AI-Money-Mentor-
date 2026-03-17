from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import os

def create_sample_cams_pdf(filename):
    doc = SimpleDocTemplate(filename, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Header
    elements.append(Paragraph("Consolidated Account Statement - CAMS", styles['Title']))
    elements.append(Spacer(1, 12))
    
    # User Info
    elements.append(Paragraph("Name: Test User", styles['Normal']))
    elements.append(Paragraph("Email: test@example.com", styles['Normal']))
    elements.append(Spacer(1, 20))

    # Fund 1: HDFC Index Fund Nifty 50 Plan - Direct Plan
    elements.append(Paragraph("HDFC Index Fund Nifty 50 Plan - Direct Plan - Growth Option (ISIN: INF179KB1897)", styles['Heading2']))
    
    data1 = [
        ["Date", "Transaction", "Amount", "Units", "Price", "Unit Balance"],
        ["01-Jan-2023", "SIP Purchase", "5,000.00", "29.412", "170.00", "29.412"],
        ["01-Feb-2023", "SIP Purchase", "5,000.00", "28.571", "175.00", "57.983"],
        ["01-Mar-2023", "SIP Purchase", "5,000.00", "27.778", "180.00", "85.761"],
        ["01-Apr-2023", "SIP Purchase", "5,000.00", "27.027", "185.00", "112.788"],
        ["01-May-2023", "SIP Purchase", "5,000.00", "26.316", "190.00", "139.104"],
        ["Closing Balance: 139.104 units", "NAV: 200.00", "Value: 27,820.80", "", "", ""]
    ]
    
    t1 = Table(data1)
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(t1)
    elements.append(Spacer(1, 20))

    # Fund 2: Parag Parikh Flexi Cap Fund - Regular Plan
    elements.append(Paragraph("Parag Parikh Flexi Cap Fund - Regular Plan - Growth (ISIN: INF846K01164)", styles['Heading2']))
    
    data2 = [
        ["Date", "Transaction", "Amount", "Units", "Price", "Unit Balance"],
        ["10-Jan-2023", "Purchase", "10,000.00", "200.000", "50.00", "200.000"],
        ["15-Jun-2023", "Purchase", "10,000.00", "181.818", "55.00", "381.818"],
        ["Closing Balance: 381.818 units", "NAV: 60.00", "Value: 22,909.08", "", "", ""]
    ]
    
    t2 = Table(data2)
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(t2)
    elements.append(Spacer(1, 20))

    # Fund 3: Axis Bluechip Fund - Direct Plan (Overlap example)
    elements.append(Paragraph("Axis Bluechip Fund - Direct Plan - Growth (ISIN: INF846K01131)", styles['Heading2']))
    
    data3 = [
        ["Date", "Transaction", "Amount", "Units", "Price", "Unit Balance"],
        ["20-Feb-2023", "Purchase", "15,000.00", "300.000", "50.00", "300.000"],
        ["Closing Balance: 300.000 units", "NAV: 52.00", "Value: 15,600.00", "", "", ""]
    ]
    
    t3 = Table(data3)
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(t3)

    doc.build(elements)
    print(f"Sample PDF created at: {filename}")

if __name__ == "__main__":
    # Ensure sample_data directory exists
    output_dir = os.path.join(os.getcwd(), "sample_data")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_file = os.path.join(output_dir, "sample_cams.pdf")
    create_sample_cams_pdf(output_file)
