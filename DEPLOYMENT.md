# Инструкции по развертыванию

## Локальное развертывание

### 1. Клонирование репозитория

```bash
git clone https://github.com/YOUR_USERNAME/veterinary_comet_cli.git
cd veterinary_comet_cli
```

### 2. Создание виртуального окружения

```bash
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
FLASK_SECRET_KEY=your-secret-key-here
PERPLEXITY_API_KEY=your-perplexity-api-key-here
FLASK_ENV=development
```

### 5. Запуск приложения

```bash
python main_app.py
```

Приложение будет доступно по адресу: http://localhost:5000

## Развертывание на сервере

### 1. Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python и pip
sudo apt install python3 python3-pip python3-venv -y

# Установка nginx (опционально)
sudo apt install nginx -y
```

### 2. Клонирование и настройка

```bash
git clone https://github.com/YOUR_USERNAME/veterinary_comet_cli.git
cd veterinary_comet_cli

# Создание виртуального окружения
python3 -m venv venv
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt

# Настройка переменных окружения
cp .env.example .env
nano .env  # Редактирование переменных
```

### 3. Настройка systemd сервиса

Создайте файл `/etc/systemd/system/veterinary-comet.service`:

```ini
[Unit]
Description=Veterinary Comet CLI
After=network.target

[Service]
User=www-data
WorkingDirectory=/path/to/veterinary_comet_cli
Environment="PATH=/path/to/veterinary_comet_cli/venv/bin"
ExecStart=/path/to/veterinary_comet_cli/venv/bin/python main_app.py
Restart=always

[Install]
WantedBy=multi-user.target
```

### 4. Запуск сервиса

```bash
sudo systemctl daemon-reload
sudo systemctl enable veterinary-comet
sudo systemctl start veterinary-comet
sudo systemctl status veterinary-comet
```

### 5. Настройка nginx (опционально)

Создайте файл `/etc/nginx/sites-available/veterinary-comet`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Активируйте сайт:

```bash
sudo ln -s /etc/nginx/sites-available/veterinary-comet /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## Docker развертывание

### 1. Создание Dockerfile

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "main_app.py"]
```

### 2. Сборка и запуск

```bash
docker build -t veterinary-comet .
docker run -p 5000:5000 --env-file .env veterinary-comet
```

## Мониторинг и логи

### Просмотр логов

```bash
# Логи приложения
tail -f logs/app.log

# Логи systemd сервиса
sudo journalctl -u veterinary-comet -f

# Логи nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Проверка состояния

```bash
# Статус сервиса
sudo systemctl status veterinary-comet

# Проверка портов
sudo netstat -tlnp | grep :5000

# Проверка процессов
ps aux | grep python
```

## Обновление приложения

```bash
# Остановка сервиса
sudo systemctl stop veterinary-comet

# Обновление кода
git pull origin main

# Активация виртуального окружения
source venv/bin/activate

# Обновление зависимостей
pip install -r requirements.txt

# Перезапуск сервиса
sudo systemctl start veterinary-comet
```

## Безопасность

### 1. Firewall

```bash
# Открытие только необходимых портов
sudo ufw allow 22    # SSH
sudo ufw allow 80    # HTTP
sudo ufw allow 443   # HTTPS
sudo ufw enable
```

### 2. SSL сертификат (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

### 3. Регулярные обновления

```bash
# Автоматические обновления безопасности
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure -plow unattended-upgrades
```

## Резервное копирование

### 1. База данных

```bash
# Создание резервной копии
sqlite3 database.db ".backup backup_$(date +%Y%m%d_%H%M%S).db"

# Автоматизация через cron
echo "0 2 * * * cd /path/to/veterinary_comet_cli && sqlite3 database.db \".backup backup_\$(date +\%Y\%m\%d_\%H\%M\%S).db\"" | crontab -
```

### 2. Файлы приложения

```bash
# Создание архива
tar -czf veterinary_comet_backup_$(date +%Y%m%d_%H%M%S).tar.gz /path/to/veterinary_comet_cli
```

## Устранение неполадок

### Частые проблемы

1. **Порт 5000 занят**
   ```bash
   sudo lsof -i :5000
   sudo kill -9 PID
   ```

2. **Проблемы с правами доступа**
   ```bash
   sudo chown -R www-data:www-data /path/to/veterinary_comet_cli
   sudo chmod -R 755 /path/to/veterinary_comet_cli
   ```

3. **Ошибки в логах**
   ```bash
   sudo journalctl -u veterinary-comet --since "1 hour ago"
   ```

### Контакты для поддержки

При возникновении проблем обращайтесь к команде разработки или создавайте issue в GitHub репозитории.
