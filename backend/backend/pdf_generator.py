"""
PDF Report Generator for F1 DRS Analysis
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io


class PDFReportGenerator:
    """Generate PDF reports for DRS simulation results"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#00d9ff'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#00d9ff'),
            spaceAfter=12,
            spaceBefore=12
        )
    
    def generate_report(self, simulation_data, input_params):
        """
        Generate PDF report from simulation data
        
        Args:
            simulation_data (dict): Complete simulation results
            input_params (dict): Input parameters used
            
        Returns:
            bytes: PDF file as bytes
        """
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Title
        title = Paragraph("F1 DRS Aero-Thermal Analysis Report", self.title_style)
        story.append(title)
        story.append(Spacer(1, 0.2*inch))
        
        # Timestamp
        timestamp = Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", self.styles['Normal'])
        story.append(timestamp)
        story.append(Spacer(1, 0.3*inch))
        
        # Input Parameters
        story.append(Paragraph("Simulation Parameters", self.heading_style))
        params_data = [
            ['Parameter', 'Value'],
            ['Track', input_params.get('track', 'N/A').upper()],
            ['Wing Material', input_params.get('wing_material', 'N/A').replace('_', ' ').title()],
            ['Speed', f"{input_params.get('speed', 'N/A')} km/h"],
            ['Laps', str(input_params.get('laps', 'N/A'))],
            ['Conditions', input_params.get('conditions', 'N/A').title()],
            ['Ambient Temp', f"{input_params.get('ambient_temp', 'N/A')}°C"]
        ]
        params_table = Table(params_data, colWidths=[3*inch, 3*inch])
        params_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00d9ff')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(params_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Thermal Results
        story.append(Paragraph("Thermal Analysis Results", self.heading_style))
        thermal_data = [
            ['Metric', 'Value'],
            ['Max Temperature', f"{simulation_data.get('max_temperature', 0):.1f}°C"],
            ['Avg Temperature', f"{simulation_data.get('avg_temperature', 0):.1f}°C"],
            ['Thermal Stress', f"{simulation_data.get('thermal_stress', 0):.1f} MPa"]
        ]
        thermal_table = Table(thermal_data, colWidths=[3*inch, 3*inch])
        thermal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff1e00')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(thermal_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Material Health
        if 'material_health' in simulation_data:
            mh = simulation_data['material_health']
            story.append(Paragraph("Material Health Analysis", self.heading_style))
            material_data = [
                ['Metric', 'Value'],
                ['Health Score', f"{mh.get('health_score', 0):.0f}%"],
                ['Status', mh.get('status', 'N/A').upper()],
                ['Fatigue Life', mh.get('fatigue_life', 'N/A')],
                ['Creep Active', 'Yes' if mh.get('creep_active') else 'No']
            ]
            material_table = Table(material_data, colWidths=[3*inch, 3*inch])
            material_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00ff88')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(material_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Wing Design Results
        if 'wing_design' in simulation_data:
            wd = simulation_data['wing_design']
            story.append(PageBreak())
            story.append(Paragraph("Wing Design Analysis", self.heading_style))
            
            # DRS Actuation
            if 'drs_actuation' in wd:
                drs = wd['drs_actuation']
                drs_data = [
                    ['Metric', 'Value'],
                    ['Force Required', f"{drs.get('force_required', 0):.1f} N"],
                    ['Safety Factor', f"{drs.get('safety_factor', 0):.2f}"],
                    ['Opening Time', f"{drs.get('opening_time', 0):.2f} s"],
                    ['Power Consumption', f"{drs.get('power_consumption', 0):.0f} W"],
                    ['Reliability', f"{drs.get('reliability_score', 0):.1f}%"]
                ]
                drs_table = Table(drs_data, colWidths=[3*inch, 3*inch])
                drs_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ffaa00')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(drs_table)
        
        # Build PDF
        doc.build(story)
        
        # Get PDF bytes
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes