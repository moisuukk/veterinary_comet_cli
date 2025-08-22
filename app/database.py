import sqlite3
import os
from datetime import datetime
import json

class DatabaseManager:
    def __init__(self, db_path="veterinary.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Создание таблиц если их нет"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица пациентов
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            animal_type VARCHAR(50) NOT NULL,
            breed VARCHAR(100),
            age VARCHAR(50),
            sex VARCHAR(10),
            weight DECIMAL(5,2),
            owner_name VARCHAR(200),
            owner_phone VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by VARCHAR(100)
        )
        ''')
        
        # Таблица консилиумов
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_name VARCHAR(100),
            complaints TEXT,
            anamnesis_history TEXT,
            anamnesis_comorbid TEXT,
            anamnesis_vaccination TEXT,
            anamnesis_environment TEXT,
            objective_exam TEXT,
            objective_labs TEXT,
            objective_imaging TEXT,
            previous_treatment TEXT,
            question TEXT,
            selected_spaces TEXT,
            responses TEXT,
            final_report TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (id)
        )
        ''')
        
        # Таблица прямых обращений
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS direct_consultations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_name VARCHAR(100),
            space_name VARCHAR(50),
            question TEXT,
            response TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_patient(self, patient_data):
        """Добавить нового пациента"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO patients (animal_type, breed, age, sex, weight, owner_name, owner_phone, created_by)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            patient_data['animal_type'],
            patient_data['breed'],
            patient_data['age'],
            patient_data['sex'],
            patient_data['weight'],
            patient_data.get('owner_name', ''),
            patient_data.get('owner_phone', ''),
            patient_data['created_by']
        ))
        
        patient_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return patient_id
    
    def add_consultation(self, consultation_data):
        """Добавить консилиум"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO consultations (patient_id, doctor_name, complaints, anamnesis_history, 
                                 anamnesis_comorbid, anamnesis_vaccination, anamnesis_environment,
                                 objective_exam, objective_labs, objective_imaging, 
                                 previous_treatment, question, selected_spaces, responses, final_report)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            consultation_data['patient_id'],
            consultation_data['doctor_name'],
            consultation_data['complaints'],
            consultation_data['anamnesis_history'],
            consultation_data['anamnesis_comorbid'],
            consultation_data['anamnesis_vaccination'],
            consultation_data['anamnesis_environment'],
            consultation_data['objective_exam'],
            consultation_data['objective_labs'],
            consultation_data['objective_imaging'],
            consultation_data['previous_treatment'],
            consultation_data['question'],
            json.dumps(consultation_data['selected_spaces']),
            json.dumps(consultation_data['responses']),
            consultation_data['final_report']
        ))
        
        consultation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return consultation_id
    
    def add_direct_consultation(self, doctor_name, space_name, question, response):
        """Добавить прямое обращение к пространству"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        INSERT INTO direct_consultations (doctor_name, space_name, question, response)
        VALUES (?, ?, ?, ?)
        ''', (doctor_name, space_name, question, response))
        
        conn.commit()
        conn.close()
    
    def get_patient(self, patient_id):
        """Получить пациента по ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM patients WHERE id = ?', (patient_id,))
        patient = cursor.fetchone()
        
        conn.close()
        
        if patient:
            return {
                'id': patient[0],
                'animal_type': patient[1],
                'breed': patient[2],
                'age': patient[3],
                'sex': patient[4],
                'weight': patient[5],
                'owner_name': patient[6],
                'owner_phone': patient[7],
                'created_at': patient[8],
                'created_by': patient[9]
            }
        return None
    
    def get_consultation_by_id(self, consultation_id):
        """Получить консилиум по ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM consultations WHERE id = ?', (consultation_id,))
        consultation = cursor.fetchone()
        
        conn.close()
        
        if consultation:
            return {
                'id': consultation[0],
                'patient_id': consultation[1],
                'doctor_name': consultation[2],
                'complaints': consultation[3],
                'anamnesis_history': consultation[4],
                'anamnesis_comorbid': consultation[5],
                'anamnesis_vaccination': consultation[6],
                'anamnesis_environment': consultation[7],
                'objective_exam': consultation[8],
                'objective_labs': consultation[9],
                'objective_imaging': consultation[10],
                'previous_treatment': consultation[11],
                'question': consultation[12],
                'selected_spaces': consultation[13],
                'responses': consultation[14],
                'final_report': consultation[15],
                'created_at': consultation[16]
            }
        return None
    
    def get_consultations_history(self, doctor_name=None, limit=20):
        """Получить историю консилиумов"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if doctor_name:
            cursor.execute('''
            SELECT c.*, p.animal_type, p.breed, p.age, p.sex, p.weight
            FROM consultations c
            JOIN patients p ON c.patient_id = p.id
            WHERE c.doctor_name = ?
            ORDER BY c.created_at DESC
            LIMIT ?
            ''', (doctor_name, limit))
        else:
            cursor.execute('''
            SELECT c.*, p.animal_type, p.breed, p.age, p.sex, p.weight
            FROM consultations c
            JOIN patients p ON c.patient_id = p.id
            ORDER BY c.created_at DESC
            LIMIT ?
            ''', (limit,))
        
        consultations = cursor.fetchall()
        conn.close()
        
        result = []
        for consultation in consultations:
            result.append({
                'id': consultation[0],
                'patient_id': consultation[1],
                'doctor_name': consultation[2],
                'complaints': consultation[3],
                'anamnesis_history': consultation[4],
                'anamnesis_comorbid': consultation[5],
                'anamnesis_vaccination': consultation[6],
                'anamnesis_environment': consultation[7],
                'objective_exam': consultation[8],
                'objective_labs': consultation[9],
                'objective_imaging': consultation[10],
                'previous_treatment': consultation[11],
                'question': consultation[12],
                'selected_spaces': consultation[13],
                'responses': consultation[14],
                'final_report': consultation[15],
                'created_at': consultation[16],
                'animal_type': consultation[17],
                'breed': consultation[18],
                'age': consultation[19],
                'sex': consultation[20],
                'weight': consultation[21]
            })
        
        return result
    
    def get_patients(self, limit=50):
        """Получить список пациентов"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
        SELECT * FROM patients
        ORDER BY created_at DESC
        LIMIT ?
        ''', (limit,))
        
        patients = cursor.fetchall()
        conn.close()
        
        result = []
        for patient in patients:
            result.append({
                'id': patient[0],
                'animal_type': patient[1],
                'breed': patient[2],
                'age': patient[3],
                'sex': patient[4],
                'weight': patient[5],
                'owner_name': patient[6],
                'owner_phone': patient[7],
                'created_at': patient[8],
                'created_by': patient[9]
            })
        
        return result
    
    def get_direct_consultations_history(self, doctor_name=None, space_name=None, limit=10):
        """Получить историю прямых обращений"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if doctor_name and space_name:
            cursor.execute('''
            SELECT * FROM direct_consultations
            WHERE doctor_name = ? AND space_name = ?
            ORDER BY created_at DESC
            LIMIT ?
            ''', (doctor_name, space_name, limit))
        elif doctor_name:
            cursor.execute('''
            SELECT * FROM direct_consultations
            WHERE doctor_name = ?
            ORDER BY created_at DESC
            LIMIT ?
            ''', (doctor_name, limit))
        else:
            cursor.execute('''
            SELECT * FROM direct_consultations
            ORDER BY created_at DESC
            LIMIT ?
            ''', (limit,))
        
        consultations = cursor.fetchall()
        conn.close()
        
        result = []
        for consultation in consultations:
            result.append({
                'id': consultation[0],
                'doctor_name': consultation[1],
                'space_name': consultation[2],
                'question': consultation[3],
                'response': consultation[4],
                'created_at': consultation[5]
            })
        
        return result
