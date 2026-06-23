# Troubleshooting Guide - Serebro Telegram Bot

## 🚨 Общие Проблемы и Решения

---

## 1. 🤖 Проблемы с Telegram Bot

### Bot не отвечает на команды

#### Симптомы:
- Команда `/start` не работает
- Кнопки не реагируют на нажатия
- Бот показывается offline

#### Возможные Причины и Решения:

##### ❌ Неверный BOT_TOKEN
```bash
# Проверка токена в .env
cat .env | grep BOT_TOKEN

# Проверка через Telegram API
curl -X GET "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getMe"
```
**Решение:** Получить новый токен у @BotFather

##### ❌ Бот не запущен
```bash
# Проверка процесса
ps aux | grep python | grep main.py

# Проверка systemd сервиса
sudo systemctl status serebro-bot

# Запуск бота
sudo systemctl start serebro-bot
```

##### ❌ Ошибки в логах
```bash
# Просмотр логов
tail -f logs/serebro_bot.log

# Последние ошибки
grep ERROR logs/serebro_bot.log | tail -10
```

### Медиафайлы не загружаются

#### Симптомы:
- "Произошла ошибка при загрузке фото"
- Файлы не сохраняются в FSM состоянии
- Timeout при загрузке больших файлов

#### Решения:

##### 📁 Проблемы с размером файла
```python
# Проверка ограничений Telegram
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB для ботов
if file_size > MAX_FILE_SIZE:
    # Уведомить пользователя об ограничении
```

##### 🔄 Timeout при обработке медиа-групп
```bash
# Увеличить timeout в конфигурации
# handlers/media.py line 285
timeout: float = 5.0  # увеличить с 3.0 до 5.0
```

---

## 2. 📊 Проблемы с Google Sheets

### Ошибка 403: Недостаточно прав

#### Симптомы:
```
Google Sheets API error: <HttpError 403 when requesting ... returned "The caller does not have permission">
```

#### Решения:

##### 🔑 Проверка Service Account
```bash
# Проверка файла ключей
ls -la service_account.json

# Проверка прав доступа
cat service_account.json | jq '.client_email'
```

##### 📋 Предоставление доступа к таблице
1. Открыть Google Sheets
2. Нажать "Поделиться"
3. Добавить email из `service_account.json`
4. Дать права "Редактор"

### Ошибка 404: Таблица не найдена

#### Симптомы:
```
Google Sheets API error: <HttpError 404 when requesting ... returned "Requested entity was not found">
```

#### Решения:

##### 🆔 Проверка GOOGLE_SPREADSHEET_ID
```bash
# Из URL таблицы
https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit#gid=0
#                                    ^^^^^^^^^^^^
# Это GOOGLE_SPREADSHEET_ID

# Проверка в .env
grep GOOGLE_SPREADSHEET_ID .env
```

### Данные не записываются в таблицу

#### Симптомы:
- Статистика показывает нули
- Новые записи не появляются
- Ошибки при вызове `add_user_data`

#### Решения:

##### 📝 Проверка структуры таблицы
```
Ожидаемая структура (столбцы A-G):
A: Timestamp
B: User ID  
C: Name
D: Salon
E: Total Photos
F: Total Videos
G: Upload Count
```

##### 🔍 Отладка API вызовов
```python
# В services/google_sheets.py добавить логирование
logger.info(f"Writing data to row {next_row}: {values}")
logger.info(f"API response: {result}")
```

---

## 3. 🔧 Проблемы с FSM States

### Состояния не сохраняются

#### Симптомы:
- Бот "забывает" загруженные файлы
- Пользователь застревает в одном состоянии
- Данные теряются между шагами

#### Решения:

##### 💾 Проверка Redis/Memory Storage
```python
# Проверка используемого storage
# main.py
dp = Dispatcher(storage=MemoryStorage())  # Только для разработки

# Для production использовать Redis
# dp = Dispatcher(storage=RedisStorage.from_url("redis://localhost:6379"))
```

##### 🔄 Сброс зависших состояний
```python
# В handlers добавить команду для админа
@router.message(Command("reset_state"))
async def reset_user_state(message: Message, state: FSMContext):
    if message.from_user.id == settings.ADMIN_USER_ID:
        await state.clear()
        await message.answer("Состояние сброшено")
```

### Неправильные переходы между состояниями

#### Симптомы:
- Пользователь может загружать медиа в неподходящем состоянии
- Кнопки не работают в определенных состояниях

#### Решения:

##### 🎯 Проверка StateFilter
```python
# Правильное использование фильтров
@router.message(StateFilter(UploadStates.waiting_for_media), F.photo)
async def handle_photo_upload(message: Message, state: FSMContext):
    # Обработка только в нужном состоянии
```

---

## 4. 🗂️ Проблемы с Файловой Системой

### Логи переполняют диск

#### Симптомы:
```bash
df -h  # Показывает заполненность диска
du -sh logs/  # Размер папки с логами
```

#### Решения:

##### 🔄 Настройка ротации логов
```python
# В main.py добавить RotatingFileHandler
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/serebro_bot.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
```

##### 🧹 Очистка старых логов
```bash
# Автоматическая очистка через cron
echo "0 2 * * * find /path/to/logs -name '*.log.*' -mtime +7 -delete" | crontab -
```

### Проблемы с правами доступа

#### Симптомы:
```
PermissionError: [Errno 13] Permission denied: 'service_account.json'
FileNotFoundError: [Errno 2] No such file or directory: '.env'
```

#### Решения:

##### 🔐 Исправление прав файлов
```bash
# Права на конфигурационные файлы
chmod 600 .env service_account.json

# Права на папку логов
mkdir -p logs
chmod 755 logs

# Владелец файлов (если запуск под другим пользователем)
sudo chown serebro-bot:serebro-bot -R /opt/serebro-telegram-bot/
```

---

## 5. 🌐 Сетевые Проблемы

### Timeout при обращении к API

#### Симптомы:
```
asyncio.exceptions.TimeoutError
aiohttp.client_exceptions.ClientTimeout
```

#### Решения:

##### ⏱️ Увеличение timeout
```python
# В main.py для Telegram
bot = Bot(token=settings.BOT_TOKEN, session=session, timeout=30)

# В services/google_sheets.py для Google API
service = build('sheets', 'v4', credentials=self.credentials, timeout=30)
```

##### 🔄 Retry механизм
```python
async def retry_request(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await func()
        except asyncio.TimeoutError:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(2 ** attempt)
```

### Проблемы с DNS

#### Симптомы:
```
aiohttp.client_exceptions.ClientConnectorError: Cannot connect to host api.telegram.org
```

#### Решения:

##### 🌐 Проверка DNS
```bash
# Проверка доступности
ping api.telegram.org
nslookup api.telegram.org

# Проверка из Python
python3 -c "import socket; print(socket.gethostbyname('api.telegram.org'))"
```

---

## 6. 🐳 Docker Проблемы

### Контейнер не запускается

#### Симптомы:
```bash
docker-compose ps  # показывает статус "Exit 1"
```

#### Решения:

##### 📋 Проверка логов
```bash
docker-compose logs serebro-bot
docker logs <container_id>
```

##### 🔧 Проверка конфигурации
```bash
# Валидация docker-compose.yml
docker-compose config

# Проверка переменных окружения
docker-compose exec serebro-bot env | grep -E "(BOT_TOKEN|GOOGLE_SPREADSHEET_ID)"
```

### Проблемы с ресурсами

#### Симптомы:
- Контейнер перезапускается
- "OOMKilled" в логах
- Медленная работа

#### Решения:

##### 📊 Мониторинг ресурсов
```bash
# Использование ресурсов
docker stats serebro-bot

# Проверка лимитов в docker-compose.yml
grep -A5 "deploy:" docker-compose.yml
```

---

## 7. 🔍 Диагностические Команды

### Проверка статуса системы

```bash
#!/bin/bash
echo "=== System Status ==="
systemctl status serebro-bot

echo "=== Docker Status ==="
docker-compose ps

echo "=== Recent Logs ==="
tail -20 logs/serebro_bot.log

echo "=== Resource Usage ==="
df -h
free -h

echo "=== Network Connectivity ==="
curl -s https://api.telegram.org/botTOKEN/getMe | jq .

echo "=== Google Sheets API Test ==="
python3 -c "
from services.google_sheets import GoogleSheetsService
service = GoogleSheetsService()
print('Google Sheets API: OK')
"
```

### Тест конфигурации

```python
#!/usr/bin/env python3
"""Скрипт проверки конфигурации"""

import os
import sys
from pathlib import Path

def check_config():
    """Проверка основных настроек"""
    
    # Проверка .env файла
    if not Path('.env').exists():
        print("❌ .env файл не найден")
        return False
    
    # Проверка обязательных переменных
    required_vars = [
        'BOT_TOKEN', 'GOOGLE_SPREADSHEET_ID',
        'ADMIN_CHAT_ID', 'MEDIA_CHAT_ID', 'ADMIN_USER_ID'
    ]
    
    for var in required_vars:
        if not os.getenv(var):
            print(f"❌ Переменная {var} не установлена")
            return False
    
    # Проверка service_account.json
    if not Path('service_account.json').exists():
        print("❌ service_account.json не найден")
        return False
    
    print("✅ Конфигурация корректна")
    return True

if __name__ == "__main__":
    if check_config():
        sys.exit(0)
    else:
        sys.exit(1)
```

---

## 8. 📞 Получение Помощи

### Контакты для поддержки:
- **Техническая документация:** `/docs/`
- **Логи системы:** `/logs/serebro_bot.log`
- **Мониторинг:** `./monitor-beget.sh`
- **Backup:** `./backup-beget.sh`

### Информация для отладки:
При обращении за помощью предоставьте:
1. Описание проблемы
2. Последние логи: `tail -50 logs/serebro_bot.log`
3. Статус сервиса: `systemctl status serebro-bot`
4. Используемая версия: `git log -1 --oneline`
5. Системная информация: `uname -a`

---

**Этот гайд покрывает 90% возможных проблем. Для сложных случаев используйте детальное логирование и системы мониторинга.**
