from flask import Flask, render_template, jsonify, request, send_file
import json
from datetime import datetime, timedelta
import os

# Import des autres modules
from database_manager import DatabaseManager
from report_generator import ReportGenerator

app = Flask(__name__)
db_manager = DatabaseManager()
report_generator = ReportGenerator()

@app.route('/')
def index():
    """Page d'accueil"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Tableau de bord"""
    today_data = db_manager.get_today_attendance()
    absent_today = db_manager.get_absent_today()
    weekly_stats = db_manager.get_weekly_stats()
    all_persons = db_manager.get_all_persons()
    
    present_count = len([row for row in today_data if row[2] is not None])
    total_persons = len(all_persons)
    absence_rate = ((total_persons - present_count) / total_persons * 100) if total_persons > 0 else 0
    
    return render_template('dashboard.html',
                         today_data=today_data,
                         absent_today=absent_today,
                         weekly_stats=weekly_stats,
                         present_count=present_count,
                         total_persons=total_persons,
                         absence_rate=absence_rate)

@app.route('/manage')
def manage_persons():
    """Gestion des personnes"""
    persons_data = db_manager.get_all_persons()
    return render_template('manage.html', persons=persons_data)

# API Routes
@app.route('/api/attendance/today')
def api_today_attendance():
    """API - Pointage du jour"""
    today_data = db_manager.get_today_attendance()
    return jsonify(today_data)

@app.route('/api/attendance/absent')
def api_absent_today():
    """API - Absents du jour"""
    absent_data = db_manager.get_absent_today()
    return jsonify(absent_data)

@app.route('/api/persons')
def api_all_persons():
    """API - Toutes les personnes"""
    persons_data = db_manager.get_all_persons()
    return jsonify(persons_data)

@app.route('/api/add_person', methods=['POST'])
def api_add_person():
    """API - Ajouter une personne"""
    name = request.json.get('name')
    role = request.json.get('role', 'Employee')
    
    if name:
        success = db_manager.add_person(name, role)
        return jsonify({'success': success, 'message': 'Personne ajoutée' if success else 'Erreur'})
    
    return jsonify({'success': False, 'message': 'Nom requis'})

# Routes de rapports
@app.route('/reports/daily')
def generate_daily_report():
    """Génère un rapport PDF quotidien"""
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    pdf_path = report_generator.generate_daily_report_pdf(date)
    return send_file(pdf_path, as_attachment=True)

@app.route('/reports/excel')
def generate_excel_report():
    """Génère un rapport Excel"""
    start_date = request.args.get('start_date', 
                                 (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', datetime.now().strftime('%Y-%m-%d'))
    
    excel_path = report_generator.generate_excel_report(start_date, end_date)
    return send_file(excel_path, as_attachment=True)

def run_web_interface():
    """Lance l'interface web"""
    print("🌐 Interface web démarrée: http://localhost:5000")
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)

if __name__ == '__main__':
    run_web_interface()