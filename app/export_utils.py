from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os
from datetime import datetime

def export_consultation_to_word(consultation_data, patient_data):
    """Экспорт консилиума в Word документ"""
    
    # Создаем документ
    doc = Document()
    
    # Заголовок
    title = doc.add_heading('ВЕТЕРИНАРНЫЙ КОНСИЛИУМ', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Дата и время
    doc.add_paragraph(f'Дата: {datetime.now().strftime("%d.%m.%Y %H:%M")}')
    doc.add_paragraph(f'Врач: {consultation_data["doctor_name"]}')
    
    # Данные пациента
    doc.add_heading('ДАННЫЕ ПАЦИЕНТА', level=1)
    doc.add_paragraph(f'Вид животного: {patient_data["animal_type"]}')
    doc.add_paragraph(f'Порода: {patient_data["breed"]}')
    doc.add_paragraph(f'Возраст: {patient_data["age"]}')
    doc.add_paragraph(f'Пол: {patient_data["sex"]}')
    doc.add_paragraph(f'Вес: {patient_data["weight"]} кг')
    doc.add_paragraph(f'Владелец: {patient_data["owner_name"]}')
    if patient_data.get("owner_phone"):
        doc.add_paragraph(f'Телефон: {patient_data["owner_phone"]}')
    
    # Клинические данные
    doc.add_heading('КЛИНИЧЕСКИЕ ДАННЫЕ', level=1)
    
    if consultation_data.get('complaints'):
        doc.add_heading('Жалобы', level=2)
        doc.add_paragraph(consultation_data['complaints'])
    
    if consultation_data.get('anamnesis_history'):
        doc.add_heading('Анамнез - История заболевания', level=2)
        doc.add_paragraph(consultation_data['anamnesis_history'])
    
    if consultation_data.get('anamnesis_comorbid'):
        doc.add_heading('Анамнез - Сопутствующие заболевания', level=2)
        doc.add_paragraph(consultation_data['anamnesis_comorbid'])
    
    if consultation_data.get('anamnesis_vaccination'):
        doc.add_heading('Анамнез - Вакцинация', level=2)
        doc.add_paragraph(consultation_data['anamnesis_vaccination'])
    
    if consultation_data.get('anamnesis_environment'):
        doc.add_heading('Анамнез - Условия содержания', level=2)
        doc.add_paragraph(consultation_data['anamnesis_environment'])
    
    if consultation_data.get('objective_exam'):
        doc.add_heading('Объективные данные - Осмотр', level=2)
        doc.add_paragraph(consultation_data['objective_exam'])
    
    if consultation_data.get('objective_labs'):
        doc.add_heading('Объективные данные - Лаборатория', level=2)
        doc.add_paragraph(consultation_data['objective_labs'])
    
    if consultation_data.get('objective_imaging'):
        doc.add_heading('Объективные данные - Инструментальные', level=2)
        doc.add_paragraph(consultation_data['objective_imaging'])
    
    if consultation_data.get('previous_treatment'):
        doc.add_heading('Принятые ранее меры', level=2)
        doc.add_paragraph(consultation_data['previous_treatment'])
    
    if consultation_data.get('question'):
        doc.add_heading('Вопрос', level=2)
        doc.add_paragraph(consultation_data['question'])
    
    # Консультации специалистов
    doc.add_heading('КОНСУЛЬТАЦИИ СПЕЦИАЛИСТОВ', level=1)
    responses = consultation_data.get('responses', {})
    
    # Обработка responses - может быть строкой или словарем
    if isinstance(responses, str):
        import json
        try:
            responses = json.loads(responses)
        except:
            responses = {}
    
    # Проверяем, что responses это словарь
    if isinstance(responses, dict):
        for space_name, response in responses.items():
            doc.add_heading(space_name, level=2)
            doc.add_paragraph(str(response))
    else:
        doc.add_paragraph("Данные консультаций недоступны")
    
    # Итоговое заключение
    if consultation_data.get('final_report'):
        doc.add_heading('ИТОГОВОЕ ЗАКЛЮЧЕНИЕ КОНСИЛИУМА', level=1)
        doc.add_paragraph(consultation_data['final_report'])
    
    # Сохраняем документ
    os.makedirs('exports', exist_ok=True)
    filename = f'exports/consultation_{datetime.now().strftime("%Y%m%d_%H%M%S")}.docx'
    doc.save(filename)
    
    return filename
