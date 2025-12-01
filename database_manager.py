import sqlite3
from datetime import datetime, timedelta

class DatabaseManager:
    def __init__(self, db_path="attendance.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialise la base de données"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                date_added DATETIME DEFAULT CURRENT_TIMESTAMP,
                role TEXT DEFAULT 'Employee'
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT NOT NULL,
                check_in DATETIME DEFAULT CURRENT_TIMESTAMP,
                check_out DATETIME,
                duration_minutes INTEGER,
                FOREIGN KEY (person_name) REFERENCES persons (name)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Base de données initialisée")
    
    def add_person(self, name, role="Employee"):
        """Ajoute une personne à la base"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("INSERT INTO persons (name, role) VALUES (?, ?)", (name, role))
            conn.commit()
            print(f"✅ Personne ajoutée: {name} ({role})")
            return True
        except sqlite3.IntegrityError:
            print(f"⚠️ Personne déjà existante: {name}")
            return False
        finally:
            conn.close()
    
    def record_check_in(self, name):
        """Enregistre une entrée"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Vérifie si la personne existe
        cursor.execute("SELECT id FROM persons WHERE name = ?", (name,))
        if cursor.fetchone() is None:
            self.add_person(name)
        
        # Enregistre l'entrée
        cursor.execute("INSERT INTO attendance (person_name) VALUES (?)", (name,))
        conn.commit()
        conn.close()
        
        print(f"✅ Pointage: {name} - {datetime.now().strftime('%H:%M:%S')}")
        return True
    
    def record_check_out(self, name):
        """Enregistre une sortie"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Trouve la dernière entrée sans sortie
        cursor.execute('''
            SELECT id, check_in FROM attendance 
            WHERE person_name = ? AND check_out IS NULL 
            ORDER BY check_in DESC LIMIT 1
        ''', (name,))
        
        result = cursor.fetchone()
        if result:
            check_in = datetime.strptime(result[1], '%Y-%m-%d %H:%M:%S')
            check_out = datetime.now()
            duration = int((check_out - check_in).total_seconds() / 60)
            
            cursor.execute(
                "UPDATE attendance SET check_out = ?, duration_minutes = ? WHERE id = ?",
                (check_out.strftime('%Y-%m-%d %H:%M:%S'), duration, result[0])
            )
            conn.commit()
            print(f"✅ Sortie enregistrée: {name} (Durée: {duration} min)")
        
        conn.close()
    
    def get_today_attendance(self):
        """Récupère le pointage d'aujourd'hui"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT p.name, p.role, a.check_in, a.check_out, a.duration_minutes
            FROM persons p
            LEFT JOIN attendance a ON p.name = a.person_name 
            AND DATE(a.check_in) = DATE('now')
            ORDER BY a.check_in DESC
        ''')
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_absent_today(self):
        """Liste des absents aujourd'hui"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, role FROM persons 
            WHERE name NOT IN (
                SELECT DISTINCT person_name FROM attendance 
                WHERE DATE(check_in) = DATE('now')
            )
        ''')
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_weekly_stats(self):
        """Statistiques de la semaine"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                DATE(check_in) as date,
                COUNT(DISTINCT person_name) as present_count
            FROM attendance 
            WHERE check_in >= DATE('now', '-7 days')
            GROUP BY DATE(check_in)
            ORDER BY date DESC
        ''')
        
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_all_persons(self):
        """Liste toutes les personnes"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT name, role, date_added FROM persons ORDER BY name
        ''')
        
        results = cursor.fetchall()
        conn.close()
        return results