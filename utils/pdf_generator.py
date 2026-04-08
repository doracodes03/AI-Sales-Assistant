from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import tempfile
import os

def create_sales_report_pdf(company, product, pitch, image_paths=None, output_path="sales_report.pdf"):
    """
    Generates a PDF report containing the sales pitch and optional embedded charts.
    """
    if image_paths is None:
        image_paths = []
        
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = styles['Heading1']
    subtitle_style = styles['Heading2']
    body_style = styles['BodyText']
    
    story = []
    
    # Title
    story.append(Paragraph(f"AI Sales Report: {company}", title_style))
    story.append(Spacer(1, 0.2 * inch))
    
    story.append(Paragraph(f"Product Focus: {product}", subtitle_style))
    story.append(Spacer(1, 0.4 * inch))
    
    # Pitch Content - splitting by lines to simulate paragraphs
    story.append(Paragraph("Sales Pitch:", subtitle_style))
    story.append(Spacer(1, 0.1 * inch))
    
    for para in pitch.split('\n'):
        if para.strip():
            story.append(Paragraph(para.strip(), body_style))
            story.append(Spacer(1, 0.1 * inch))
            
    # Add embedded charts if they exist
    if image_paths:
        story.append(PageBreak())
        story.append(Paragraph("Visual Insights:", title_style))
        story.append(Spacer(1, 0.2 * inch))
        
        for img_path in image_paths:
            if os.path.exists(img_path):
                img = Image(img_path, width=5*inch, height=3*inch)
                img.hAlign = 'CENTER'
                story.append(img)
                story.append(Spacer(1, 0.4 * inch))
                
    doc.build(story)
    return output_path
