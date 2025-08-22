# Veterinary Comet CLI

CLI приложение для ветеринарной клиники с системой управления пациентами.

## Описание

Veterinary Comet CLI - это командная строка приложение для управления данными ветеринарной клиники. Приложение предоставляет удобный интерфейс для работы с пациентами, записями и экспортом данных.

## Возможности

- 🔐 Система аутентификации
- 🗄️ Управление базой данных
- 📊 Экспорт данных
- 📝 Логирование операций
- 🖥️ CLI интерфейс

## Установка

1. Клонируйте репозиторий:
```bash
git clone https://github.com/your-username/veterinary_comet_cli.git
cd veterinary_comet_cli
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
```

3. Активируйте виртуальное окружение:
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

4. Установите зависимости:
```bash
pip install -r requirements.txt
```

5. Настройте переменные окружения:
```bash
cp env.example .env
# Отредактируйте .env файл
```

## Использование

```bash
python main_app.py
```

## Структура проекта

```
veterinary_comet_cli/
├── app/                    # Основное приложение
│   ├── __init__.py
│   ├── auth.py            # Аутентификация
│   ├── database.py        # Работа с БД
│   └── export_utils.py    # Экспорт данных
├── cli/                   # CLI интерфейс
├── exports/               # Экспортированные файлы
├── logs/                  # Логи
├── main_app.py            # Главный файл
└── requirements.txt       # Зависимости
```

## Требования

- Python 3.8+
- Зависимости указаны в `requirements.txt`

## Лицензия

Этот проект распространяется под лицензией, указанной в файле `LICENSE`.

## Автор

Создано для ветеринарной клиники Comet.
