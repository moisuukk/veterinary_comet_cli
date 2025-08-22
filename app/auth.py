from functools import wraps
from flask import session, redirect, url_for, request

# Список врачей клиники
DOCTORS = [
    "Иванов И.И.",
    "Петров П.П.", 
    "Сидоров С.С.",
    "Козлова К.К.",
    "Морозова М.М."
]

def login_required(f):
    """Декоратор для проверки авторизации"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'doctor_name' not in session:
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def get_current_doctor():
    """Получить имя текущего врача"""
    return session.get('doctor_name')

def is_logged_in():
    """Проверить авторизацию"""
    return 'doctor_name' in session
