# 🔧 Настройка пространств Perplexity

## ✅ **Исправленные проблемы:**

### 1. **Настроенные пространства:**
- ✅ **ФАРМАКОЛОГИЯ**: `klinicheskaia-farmakologiia-xqAz.EcPRVal_a8SA6mzJw`
- ✅ **ТЕРАПИЯ**: `infuzionnaia-terapiia-ywUdaKT6RPS.Tn0tuq1k6g`
- ✅ **ОРИТ**: `orit-JCh1vARCT5iUTpe1wJOo_A`

### 2. **Исправленные ошибки:**
- ✅ Ошибка экспорта: "tuple indices must be integers or slices, not str"
- ✅ Предупреждения о ненастроенных пространствах
- ✅ Обработка responses в функции экспорта

## 📋 **Как настроить остальные пространства:**

### 1. **Создайте файл `.env`** (если его нет):
```bash
copy env_template.txt .env
```

### 2. **Получите API ключ Perplexity:**
1. Зайдите на https://www.perplexity.ai/
2. Создайте аккаунт или войдите
3. Перейдите в Settings → API Keys
4. Создайте новый API ключ

### 3. **Настройте `.env` файл:**
```env
# Perplexity API Configuration
API_KEY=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

# Настроенные пространства (уже работают)
PHARMACOLOGY_SPACE=klinicheskaia-farmakologiia-xqAz.EcPRVal_a8SA6mzJw
THERAPY_SPACE=infuzionnaia-terapiia-ywUdaKT6RPS.Tn0tuq1k6g
ICU_SPACE=orit-JCh1vARCT5iUTpe1wJOo_A
DIAGNOSTICS_SPACE=your_diagnostics_space_id
INFECTIOUS_SPACE=your_infectious_space_id
DENTISTRY_SPACE=your_dentistry_space_id
NUTRITION_SPACE=your_nutrition_space_id
ULTRASOUND_SPACE=your_ultrasound_space_id
CONSILIUM_SPACE=your_consilium_space_id

# API Configuration
PERPLEXITY_BASE_URL=https://api.perplexity.ai/chat/completions
MODEL=sonar-pro

# System Configuration
DEBUG=false
LOG_LEVEL=INFO
TIMEOUT=30
```

### 4. **Как получить ID пространств:**

#### **Вариант 1: Использовать существующие пространства**
1. Зайдите на https://www.perplexity.ai/
2. Найдите нужные пространства в поиске
3. Скопируйте ID из URL (например: `space-name-xyz123`)

#### **Вариант 2: Создать свои пространства**
1. В Perplexity создайте новое пространство
2. Загрузите документы по специализации
3. Скопируйте ID пространства

### 5. **Проверка настроек:**
```bash
python main_app.py
```

Если все настроено правильно, вы увидите:
```
✅ Пространства настроены: ФАРМАКОЛОГИЯ, ТЕРАПИЯ, ОРИТ
⚠️ Не настроены: ДИАГНОСТИКА, ИНФЕКЦИИ, СТОМАТОЛОГИЯ, ДИЕТОЛОГИЯ, УЗИ, КОНСИЛИУМ
```

## 🎯 **Текущий статус:**

### ✅ **Работающие пространства:**
- 🏥 **ФАРМАКОЛОГИЯ** - Подбор препаратов и расчет дозировок
- 🩹 **ТЕРАПИЯ** - Общие терапевтические рекомендации  
- ⚕️ **ОРИТ** - Критическая помощь и интенсивная терапия

### ⚠️ **Требуют настройки:**
- 🔬 **ДИАГНОСТИКА** - Дифференциальная диагностика
- 🦠 **ИНФЕКЦИИ** - Инфекционные заболевания
- 🦷 **СТОМАТОЛОГИЯ** - Стоматологические проблемы
- 🥗 **ДИЕТОЛОГИЯ** - Питание и диета
- 📊 **УЗИ** - Ультразвуковая диагностика
- 📋 **КОНСИЛИУМ** - Итоговое заключение

## 🚀 **Запуск проекта:**

```bash
# Активируйте виртуальное окружение (если нужно)
venv\Scripts\activate

# Запустите приложение
python main_app.py

# Откройте браузер
http://127.0.0.1:5000
```

## 📞 **Поддержка:**

Если у вас возникли проблемы:
1. Проверьте правильность API ключа
2. Убедитесь, что ID пространств корректны
3. Проверьте логи в консоли на наличие ошибок
