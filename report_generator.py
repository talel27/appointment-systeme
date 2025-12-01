import sqlite3
from datetime import datetime, timedelta
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import matplotlib.pyplot as plt
import os

class ReportGenerator:
    def __init__(self, db_path="attendance.db"):
        self.db_path = db_path
        self.reports_dir = "attendance_data"
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_daily_report_pdf(self, date=None):
        """Génère un rapport PDF quotidien"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        filename = f"{self.reports_dir}/rapport_quotidien_{date}.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        story = []
        
        # Titre
        title = Paragraph(f"Rapport de Pointage - {date}", styles['Title'])
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Connexion à la base
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Données des présents
        cursor.execute('''
            SELECT p.name, p.role, a.check_in, a.check_out, a.duration_minutes
            FROM attendance a
            JOIN persons p ON a.person_name = p.name
            WHERE DATE(a.check_in) = ?
            ORDER BY a.check_in
        ''', (date,))
        present_data = cursor.fetchall()
        
        # Données des absents
        cursor.execute('''
            SELECT name, role FROM persons 
            WHERE name NOT IN (
                SELECT DISTINCT person_name FROM attendance 
                WHERE DATE(check_in) = ?
            )
        ''', (date,))
        absent_data = cursor.fetchall()
        conn.close()
        
        # Tableau des présents
        if present_data:
            story.append(Paragraph("Personnes Présentes:", styles['Heading2']))
            present_table_data = [['Nom', 'Rôle', 'Arrivée', 'Départ', 'Durée (min)']]
            
            for name, role, check_in, check_out, duration in present_data:
                check_in_time = check_in[11:16] if check_in else "N/A"
                check_out_time = check_out[11:16] if check_out else "En cours"
                duration_str = str(duration) if duration else "-"
                present_table_data.append([name, role, check_in_time, check_out_time, duration_str])
            
            present_table = Table(present_table_data)
            present_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(present_table)
            story.append(Spacer(1, 12))
        
        # Tableau des absents
        if absent_data:
            story.append(Paragraph("Personnes Absentes:", styles['Heading2']))
            absent_table_data = [['Nom', 'Rôle']]
            
            for name, role in absent_data:
                absent_table_data.append([name, role])
            
            absent_table = Table(absent_table_data)
            absent_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightcoral),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(absent_table)
        
        # Statistiques
        total_persons = len(present_data) + len(absent_data)
        presence_rate = (len(present_data) / total_persons * 100) if total_persons > 0 else 0
        
        stats_text = f"""
        <b>Statistiques du jour:</b><br/>
        Total personnes: {total_persons}<br/>
        Présents: {len(present_data)}<br/>
        Absents: {len(absent_data)}<br/>
        Taux de présence: {presence_rate:.1f}%<br/>
        """
        
        story.append(Spacer(1, 12))
        story.append(Paragraph(stats_text, styles['Normal']))
        
        doc.build(story)
        print(f"📊 Rapport PDF généré: {filename}")
        return filename
    
    def generate_excel_report(self, start_date=None, end_date=None):
        """Génère un rapport Excel"""
        if start_date is None:
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                p.name,
                p.role,
                DATE(a.check_in) as date,
                TIME(a.check_in) as check_in,
                TIME(a.check_out) as check_out,
                a.duration_minutes
            FROM attendance a
            JOIN persons p ON a.person_name = p.name
            WHERE DATE(a.check_in) BETWEEN ? AND ?
            ORDER BY date, p.name
        '''
        
        df = pd.read_sql_query(query, conn, params=[start_date, end_date])
        conn.close()
        
        filename = f"{self.reports_dir}/rapport_{start_date}_a_{end_date}.xlsx"
        df.to_excel(filename, index=False)
        
        print(f"📈 Rapport Excel généré: {filename}")
        return filename