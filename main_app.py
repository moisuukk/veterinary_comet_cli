from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_file
import os
import sqlite3
import json
import logging
from datetime import datetime
import markdown
from markupsafe import Markup

from app.database import DatabaseManager
from app.auth import login_required, get_current_doctor, DOCTORS
from app.export_utils import export_consultation_to_word
from cli.spaces import SPECIALIZATIONS
from cli.perplexity_api import PerplexityAPI
from cli.consilium_coordinator import ConsultationCoordinator

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'your-secret-key-change-this')

# Инициализация БД
db = DatabaseManager()

# Добавляем фильтр для markdown
@app.template_filter('markdown')
def markdown_filter(text):
    """Фильтр для конвертации markdown в HTML"""
    if not text:
        return ''
    html = markdown.markdown(
        text,
        extensions=['extra', 'codehilite', 'toc', 'tables'],
        extension_configs={
            'codehilite': {'css_class': 'highlight'}
        }
    )
    return Markup(html)

@app.route('/')
def index():
    """Главная страница - редирект на консилиум"""
    if not session.get('doctor_name'):
        return redirect(url_for('login'))
    return redirect(url_for('consilium'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Авторизация врача"""
    if request.method == 'POST':
        doctor_name = request.form.get('doctor_name')
        if doctor_name in DOCTORS:
            session['doctor_name'] = doctor_name
            next_page = request.args.get('next')
            return redirect(next_page or url_for('consilium'))
        else:
            flash('Неверное имя врача')
    
    return render_template('login.html', doctors=DOCTORS)

@app.route('/logout')
def logout():
    """Выход"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/consilium')
@login_required
def consilium():
    """Страница консилиума"""
    return render_template('consilium_form.html', current_doctor=get_current_doctor())

@app.route('/consilium/submit', methods=['POST'])
@login_required
def submit_consilium():
    """Обработка формы консилиума"""
    try:
        # Получение данных из формы
        patient_data = {
            'animal_type': request.form.get('animal_type'),
            'breed': request.form.get('breed'),
            'age': request.form.get('age'),
            'sex': request.form.get('sex'),
            'weight': float(request.form.get('weight', 0)),
            'owner_name': request.form.get('owner_name', ''),
            'owner_phone': request.form.get('owner_phone', ''),
            'created_by': get_current_doctor()
        }
        
        # Сохранение пациента
        patient_id = db.add_patient(patient_data)
        
        # Данные консилиума
        consultation_data = {
            'patient_id': patient_id,
            'doctor_name': get_current_doctor(),
            'complaints': request.form.get('complaints'),
            'anamnesis_history': request.form.get('anamnesis_history'),
            'anamnesis_comorbid': request.form.get('anamnesis_comorbid'),
            'anamnesis_vaccination': request.form.get('anamnesis_vaccination'),
            'anamnesis_environment': request.form.get('anamnesis_environment'),
            'objective_exam': request.form.get('objective_exam'),
            'objective_labs': request.form.get('objective_labs'),
            'objective_imaging': request.form.get('objective_imaging'),
            'previous_treatment': request.form.get('previous_treatment'),
            'question': request.form.get('question'),
            'selected_spaces': request.form.getlist('spaces'),
            'responses': {},
            'final_report': ''
        }
        
        # Запросы к пространствам
        api = PerplexityAPI()
        responses = {}
        selected_spaces = consultation_data['selected_spaces']
        
        for space_name in selected_spaces:
            if space_name in SPECIALIZATIONS:
                spec = SPECIALIZATIONS[space_name]
                space_id = spec['space']
                if space_id:
                    # Формирование запроса
                    prompt_parts = []
                    for field in spec['fields']:
                        value = consultation_data.get(field, '') or patient_data.get(field, '')
                        if value:
                            prompt_parts.append(f"{field}: {value}")
                    
                    prompt = "\n".join(prompt_parts)
                    
                    try:
                        # Используем детальный режим для консилиума
                        response = api.query_space_detailed(space_id, prompt, research_mode=True)
                        responses[space_name] = response
                    except Exception as e:
                        responses[space_name] = f"Ошибка: {str(e)}"
        
        # Итоговый отчет
        if 'КОНСИЛИУМ' in selected_spaces and SPECIALIZATIONS['КОНСИЛИУМ']['space']:
            all_data = {**patient_data, **consultation_data}
            consilium_prompt = "\n".join([
                f"Пациент: {patient_data['animal_type']}, {patient_data['breed']}, {patient_data['age']}",
                f"Жалобы: {consultation_data['complaints']}",
                "\nМнения специалистов:",
                *[f"{name}: {resp}" for name, resp in responses.items()],
                "\nСоставьте итоговое заключение консилиума."
            ])
            
            try:
                final_report = api.query_space_detailed(SPECIALIZATIONS['КОНСИЛИУМ']['space'], consilium_prompt, research_mode=True)
            except Exception as e:
                final_report = f"Ошибка генерации заключения: {str(e)}"
        else:
            final_report = "Итоговое заключение не запрашивалось"
        
        # Обновление данных
        consultation_data['responses'] = responses
        consultation_data['final_report'] = final_report
        
        # Сохранение в БД
        consultation_id = db.add_consultation(consultation_data)
        
        # Десериализуем JSON данные для шаблона
        consultation_data['responses'] = responses  # Уже словарь
        consultation_data['selected_spaces'] = selected_spaces  # Уже список
        
        return render_template('consilium_result.html', 
                             patient=patient_data,
                             consultation=consultation_data,
                             consultation_id=consultation_id)
        
    except Exception as e:
        flash(f'Ошибка при обработке консилиума: {str(e)}')
        return redirect(url_for('consilium'))

@app.route('/space/<space_name>')
@login_required
def space_chat(space_name):
    """Страница прямого общения с пространством"""
    if space_name.upper() not in SPECIALIZATIONS:
        flash('Неизвестное пространство')
        return redirect(url_for('consilium'))
    
    # История обращений к этому пространству
    history = db.get_direct_consultations_history(
        doctor_name=get_current_doctor(),
        space_name=space_name.upper(),
        limit=10
    )
    
    return render_template('space_chat.html', 
                         space_name=space_name.upper(),
                         history=history,
                         current_doctor=get_current_doctor())

@app.route('/space/<space_name>/ask', methods=['POST'])
@login_required
def ask_space(space_name):
    """Отправка вопроса в пространство в режиме исследования"""
    question = request.form.get('question')
    research_mode = request.form.get('research_mode', 'on') == 'on'
    
    if not question:
        return jsonify({'error': 'Пустой вопрос'})
    
    space_name = space_name.upper()
    if space_name not in SPECIALIZATIONS:
        return jsonify({'error': 'Неизвестное пространство'})
    
    try:
        api = PerplexityAPI()
        space_id = SPECIALIZATIONS[space_name]['space']
        
        if not space_id:
            return jsonify({'error': 'Пространство не настроено'})
        
        # Используем детальный режим запроса
        if research_mode:
            response = api.query_space_detailed(space_id, question, research_mode=True)
        else:
            response = api.query_space(space_id, question)
        
        # Конвертируем Markdown в HTML
        html_response = markdown.markdown(
            response, 
            extensions=['extra', 'codehilite', 'toc'],
            extension_configs={
                'codehilite': {'css_class': 'highlight'}
            }
        )
        
        # Сохранение в БД
        db.add_direct_consultation(
            doctor_name=get_current_doctor(),
            space_name=space_name,
            question=question,
            response=response  # Сохраняем исходный markdown
        )
        
        return jsonify({
            'success': True,
            'response': html_response,  # Отправляем HTML
            'markdown': response,       # И исходный markdown
            'timestamp': datetime.now().strftime('%d.%m.%Y %H:%M'),
            'research_mode': research_mode
        })
        
    except Exception as e:
        return jsonify({'error': f'Ошибка: {str(e)}'})

@app.route('/history')
@login_required
def history():
    """История консилиумов"""
    consultations = db.get_consultations_history(
        doctor_name=get_current_doctor(),
        limit=20
    )
    return render_template('history.html', consultations=consultations)

@app.route('/patients')
@login_required
def patients():
    """Список пациентов"""
    patients_list = db.get_patients(limit=50)
    return render_template('patient_list.html', patients=patients_list)

@app.route('/export/<int:consultation_id>')
@login_required
def export_consultation(consultation_id):
    """Экспорт консилиума в Word"""
    try:
        # Получаем данные консилиума из БД
        consultation = db.get_consultation_by_id(consultation_id)
        if not consultation:
            flash('Консилиум не найден')
            return redirect(url_for('history'))
        
        # Получаем данные пациента
        patient = db.get_patient(consultation['patient_id'])
        if not patient:
            flash('Данные пациента не найдены')
            return redirect(url_for('history'))
        
        # Подготовка данных для экспорта
        consultation_data = {
            'doctor_name': consultation['doctor_name'],
            'complaints': consultation['complaints'],
            'anamnesis_history': consultation['anamnesis_history'],
            'anamnesis_comorbid': consultation['anamnesis_comorbid'],
            'anamnesis_vaccination': consultation['anamnesis_vaccination'],
            'anamnesis_environment': consultation['anamnesis_environment'],
            'objective_exam': consultation['objective_exam'],
            'objective_labs': consultation['objective_labs'],
            'objective_imaging': consultation['objective_imaging'],
            'previous_treatment': consultation['previous_treatment'],
            'question': consultation['question'],
            'responses': json.loads(consultation['responses']) if consultation['responses'] else {},
            'final_report': consultation['final_report']
        }
        
        patient_data = {
            'animal_type': patient['animal_type'],
            'breed': patient['breed'],
            'age': patient['age'],
            'sex': patient['sex'],
            'weight': patient['weight'],
            'owner_name': patient['owner_name'],
            'owner_phone': patient['owner_phone']
        }
        
        # Экспорт в Word
        filepath = export_consultation_to_word(consultation_data, patient_data)
        
        return send_file(filepath, as_attachment=True, 
                        download_name=f'consultation_{consultation_id}.docx')
        
    except Exception as e:
        app.logger.error(f'Ошибка экспорта консилиума {consultation_id}: {str(e)}')
        flash(f'Ошибка экспорта: {str(e)}')
        return redirect(url_for('history'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
