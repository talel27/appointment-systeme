import threading
import time
import random
from datetime import datetime

# Import des modules
from database_manager import DatabaseManager
from face_detector import FaceDetector
from web_interface import run_web_interface

class SmartAttendanceSystem:
    def __init__(self):
        self.db = DatabaseManager()
        self.face_detector = FaceDetector()
        self.users = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
        self.last_detection = {}
        
        # Initialisation des utilisateurs
        for user in self.users:
            self.db.add_person(user)
        
        print("\n" + "="*60)
        print("🚀 SMART ATTENDANCE SYSTEM")
        print("="*60)
        print(f"🔧 Détection faciale: {'✅ ACTIVÉE' if self.face_detector.is_cv2_available() else '❌ SIMULATION'}")
        print(f"👥 Utilisateurs: {len(self.users)}")
        print(f"🌐 Interface web: http://localhost:5000")
        print("="*60)
    
    def run_face_detection(self):
        """Lance la détection faciale"""
        if not self.face_detector.is_cv2_available():
            print("🔧 Passage en mode simulation")
            self.run_simulation()
            return
        
        print("\n🎥 MODE DÉTECTION FACIALE")
        print("• Appuyez sur 'Q' pour quitter")
        print("• Détection automatique activée")
        
        import cv2
        
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                print("❌ Webcam non disponible")
                self.run_simulation()
                return
            
            print("✅ Webcam initialisée")
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Détection
                processed_frame, detected_names = self.face_detector.simulate_detection(frame)
                
                # Gestion des pointages
                current_time = time.time()
                for name in detected_names:
                    if name not in self.last_detection or (current_time - self.last_detection[name]) > 30:
                        self.db.record_check_in(name)
                        self.last_detection[name] = current_time
                
                # Affichage
                cv2.putText(processed_frame, "SMART ATTENDANCE - Q=Quit", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                cv2.imshow('Face Detection', processed_frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
        except Exception as e:
            print(f"❌ Erreur webcam: {e}")
            self.run_simulation()
    def simulate_detection(self, frame):
        if not self.cv2_available or frame is None:
          return frame, []
    
        return self.recognize_faces(frame)

    def run_simulation(self):
        """Lance la simulation"""
        print("\n🤖 MODE SIMULATION")
        print("• Arrivées/départs automatiques")
        print("• Commandes manuelles disponibles")
        
        # Simulation automatique
        auto_thread = threading.Thread(target=self.auto_simulation, daemon=True)
        auto_thread.start()
        
        self.manual_interface()
    
    def auto_simulation(self):
        """Simulation automatique"""
        while True:
            time.sleep(random.randint(20, 40))
            
            if random.random() > 0.4:  # Arrivée
                user = random.choice(self.users)
                current_time = time.time()
                
                if user not in self.last_detection or (current_time - self.last_detection[user]) > 30:
                    self.db.record_check_in(user)
                    self.last_detection[user] = current_time
                    print(f"🤖 [AUTO] {user} arrive à {datetime.now().strftime('%H:%M:%S')}")
            else:  # Départ
                user = random.choice(self.users)
                self.db.record_check_out(user)
                print(f"🤖 [AUTO] {user} part à {datetime.now().strftime('%H:%M:%S')}")
    
    def manual_interface(self):
        """Interface manuelle"""
        while True:
            print("\n" + "="*40)
            print("🎮 COMMANDES MANUELLES")
            print("="*40)
            print("A - Simuler arrivée")
            print("D - Simuler départ") 
            print("S - Statistiques")
            print("N - Nouvel utilisateur")
            print("Q - Quitter")
            print("="*40)
            
            try:
                choice = input("Choix: ").strip().upper()
                
                if choice == 'Q':
                    break
                elif choice == 'A':
                    user = random.choice(self.users)
                    self.db.record_check_in(user)
                    print(f"✅ {user} arrive")
                elif choice == 'D':
                    user = random.choice(self.users)
                    self.db.record_check_out(user)
                    print(f"🚪 {user} part")
                elif choice == 'S':
                    self.show_stats()
                elif choice == 'N':
                    self.add_user()
            except KeyboardInterrupt:
                break
    
    def add_user(self):
        """Ajoute un utilisateur"""
        name = input("📝 Nom: ").strip()
        if name and name not in self.users:
            self.users.append(name)
            self.db.add_person(name)
            print(f"✅ {name} ajouté")
    
    def show_stats(self):
        """Affiche les statistiques"""
        today_data = self.db.get_today_attendance()
        presents = [row for row in today_data if row[2] is not None]
        
        print(f"\n📊 Présents: {len(presents)}/{len(self.users)}")
        for name, role, check_in, check_out, duration in presents:
            check_in_time = check_in[11:16] if check_in else "N/A"
            check_out_time = check_out[11:16] if check_out else "En cours"
            print(f"   • {name}: {check_in_time} → {check_out_time}")
    
    def run(self):
        """Lance l'application complète"""
        # Interface web
        web_thread = threading.Thread(target=run_web_interface, daemon=True)
        web_thread.start()
        time.sleep(2)
        
        # Détection ou simulation
        if self.face_detector.is_cv2_available():
            self.run_face_detection()
        else:
            self.run_simulation()

if __name__ == "__main__":
    system = SmartAttendanceSystem()
    system.run()