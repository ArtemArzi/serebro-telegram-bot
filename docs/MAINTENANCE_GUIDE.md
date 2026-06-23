# Maintenance Guide - Serebro Telegram Bot

## 🔧 Руководство по Обслуживанию

Этот документ описывает процедуры регулярного обслуживания, мониторинга и обновления Serebro Telegram Bot в production среде.

---

## 📅 Регулярное Обслуживание

### Ежедневные Задачи (Автоматизированы)

#### 🔍 Мониторинг Здоровья Системы
```bash
# Автоматический скрипт (каждые 5 минут)
./monitor-beget.sh

# Проверяемые метрики:
# - Статус процесса бота
# - Использование CPU и RAM
# - Свободное место на диске
# - Доступность API (Telegram, Google Sheets)
# - Количество ошибок в логах
```

#### 💾 Автоматические Бэкапы
```bash
# Ежедневный бэкап (в 2:00 ночи)
0 2 * * * /opt/serebro-telegram-bot/backup-beget.sh

# Содержимое бэкапа:
# - Конфигурационные файлы (.env, service_account.json)
# - Логи приложения
# - Docker образы
# - База данных состояний (если используется Redis)
```

### Еженедельные Задачи

#### 📊 Анализ Логов
```bash
# Анализ ошибок за неделю
grep ERROR logs/serebro_bot.log | tail -100

# Статистика использования
grep "User.*uploaded" logs/serebro_bot.log | wc -l

# Проверка производительности
grep "processing time" logs/serebro_bot.log | awk '{print $NF}' | sort -n
```

#### 🧹 Очистка Системы
```bash
# Очистка старых логов (старше 30 дней)
find logs/ -name "*.log.*" -mtime +30 -delete

# Очистка Docker кэша
docker system prune -f

# Проверка места на диске
df -h
du -sh /opt/serebro-telegram-bot/
```

### Месячные Задачи

#### 🔄 Обновление Зависимостей
```bash
# Проверка устаревших пакетов
pip list --outdated

# Обновление в тестовой среде сначала
pip install --upgrade aiogram google-api-python-client

# Тестирование основной функциональности
python test_basic_functionality.py
```

#### 📈 Анализ Производительности
```bash
# Статистика использования за месяц
python scripts/monthly_report.py

# Метрики производительности:
# - Среднее время отклика
# - Количество обработанных запросов
# - Частота ошибок
# - Использование ресурсов
```

---

## 🚨 Процедуры Экстренного Реагирования

### Бот Не Отвечает

#### Быстрая Диагностика (2-3 минуты)
```bash
# 1. Проверка статуса сервиса
sudo systemctl status serebro-bot

# 2. Проверка процессов
ps aux | grep python | grep main.py

# 3. Последние ошибки
tail -20 logs/serebro_bot.log

# 4. Проверка сети
curl -s "https://api.telegram.org/bot$BOT_TOKEN/getMe"
```

#### Автоматическое Восстановление
```bash
# Перезапуск сервиса
sudo systemctl restart serebro-bot

# Если не помогает - полный перезапуск контейнера
docker-compose restart serebro-bot

# Проверка восстановления
sleep 30
curl -s "https://api.telegram.org/bot$BOT_TOKEN/getMe"
```

### Критические Ошибки

#### Google Sheets API Недоступно
```bash
# Симптомы: ошибки 403, 429, 500 от Google API

# 1. Проверка статуса Google Services
curl -s https://www.google.com/appsstatus/dashboard/

# 2. Проверка квот API
# Google Cloud Console -> APIs & Services -> Quotas

# 3. Временное решение - переключение на backup таблицу
export GOOGLE_SPREADSHEET_ID="backup_sheet_id"
sudo systemctl restart serebro-bot
```

#### Переполнение Диска
```bash
# Симптомы: "No space left on device"

# 1. Экстренная очистка
sudo journalctl --vacuum-time=3d  # Очистка systemd логов
docker system prune -af           # Очистка Docker
find /tmp -mtime +1 -delete      # Очистка временных файлов

# 2. Остановка неважных сервисов временно
sudo systemctl stop nginx mysql

# 3. Анализ использования места
du -sh /* | sort -hr | head -10
```

#### Утечка Памяти
```bash
# Симптомы: OOMKilled в логах, медленная работа

# 1. Проверка использования памяти
free -h
ps aux --sort=-%mem | head -10

# 2. Перезапуск с ограничением памяти
docker-compose down
# Уменьшить memory limit в docker-compose.yml
docker-compose up -d

# 3. Включение swap если недостаточно RAM
sudo swapon --show
```

---

## 🔄 Процедуры Обновления

### Обновление Кода Бота

#### Подготовка к Обновлению
```bash
# 1. Создание бэкапа текущей версии
./backup-beget.sh

# 2. Проверка статуса перед обновлением
git status
git log -5 --oneline

# 3. Остановка сервиса
sudo systemctl stop serebro-bot
```

#### Процесс Обновления
```bash
# 1. Получение нового кода
git fetch origin
git checkout main
git pull origin main

# 2. Обновление зависимостей
pip install -r requirements-production.txt

# 3. Проверка конфигурации
python check_config.py

# 4. Тестирование в test режиме
export BOT_ENV=test
python main.py &
TEST_PID=$!

# Тестирование основных функций
sleep 10
kill $TEST_PID
```

#### Развертывание Обновления
```bash
# 1. Zero-downtime deployment с Docker
docker-compose build serebro-bot
docker-compose up -d --no-deps serebro-bot

# 2. Проверка работоспособности
sleep 30
curl -s "https://api.telegram.org/bot$BOT_TOKEN/getMe"

# 3. Мониторинг после обновления (15 минут)
watch -n 30 'systemctl status serebro-bot'
```

### Откат к Предыдущей Версии

#### Быстрый Откат
```bash
# 1. Восстановление из бэкапа
./restore-beget.sh latest

# 2. Откат кода
git checkout HEAD~1

# 3. Перезапуск сервиса
sudo systemctl restart serebro-bot

# 4. Проверка функциональности
python test_basic_functionality.py
```

---

## 📊 Мониторинг и Алерты

### Ключевые Метрики

#### Производительность
```bash
# Response time (время отклика)
grep "API call duration" logs/serebro_bot.log | awk '{print $NF}' | sort -n

# Throughput (пропускная способность)
grep "User.*uploaded" logs/serebro_bot.log | wc -l

# Error rate (частота ошибок)
error_count=$(grep ERROR logs/serebro_bot.log | wc -l)
total_requests=$(grep "User.*request" logs/serebro_bot.log | wc -l)
error_rate=$(echo "scale=4; $error_count / $total_requests * 100" | bc)
```

#### Ресурсы Системы
```bash
# CPU Usage
top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1

# Memory Usage
free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}'

# Disk Usage
df -h / | awk 'NR==2 {print $5}' | cut -d'%' -f1

# Network I/O
iftop -t -s 10
```

### Настройка Алертов

#### Email Уведомления
```bash
# Скрипт для отправки алертов (alerts.sh)
#!/bin/bash

# Проверка критических метрик
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.0f", $3/$2 * 100.0}')
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | cut -d'%' -f1)

# Пороговые значения
if [ "$CPU_USAGE" -gt 80 ] || [ "$MEMORY_USAGE" -gt 85 ] || [ "$DISK_USAGE" -gt 90 ]; then
    echo "ALERT: High resource usage detected" | mail -s "Serebro Bot Alert" admin@salon.com
fi

# Проверка ошибок в логах
ERROR_COUNT=$(tail -100 logs/serebro_bot.log | grep ERROR | wc -l)
if [ "$ERROR_COUNT" -gt 5 ]; then
    echo "ALERT: Multiple errors detected in logs" | mail -s "Serebro Bot Errors" admin@salon.com
fi
```

#### Telegram Уведомления
```python
# alerts.py - отправка алертов в Telegram
import asyncio
import aiohttp
from datetime import datetime

async def send_alert(message):
    """Отправка критического уведомления админу"""
    bot_token = "YOUR_ALERT_BOT_TOKEN"
    admin_chat_id = "ADMIN_CHAT_ID"
    
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    alert_message = f"""
🚨 CRITICAL ALERT 🚨
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Service: Serebro Telegram Bot

{message}

Please check the system immediately!
    """
    
    async with aiohttp.ClientSession() as session:
        await session.post(url, json={
            'chat_id': admin_chat_id,
            'text': alert_message
        })
```

---

## 📋 Плановое Обслуживание

### Ежемесячное Техническое Обслуживание

#### Список Задач
```markdown
- [ ] Анализ логов за месяц
- [ ] Проверка использования ресурсов
- [ ] Обновление зависимостей (тестирование)
- [ ] Проверка бэкапов (восстановление тестового)
- [ ] Анализ производительности API
- [ ] Обзор пользовательской активности
- [ ] Планирование улучшений
```

#### Документирование Изменений
```bash
# Создание отчета о техническом обслуживании
cat > maintenance_report_$(date +%Y-%m).md << EOF
# Maintenance Report - $(date +"%B %Y")

## Performed Tasks:
- [x] Log analysis completed
- [x] Resource usage reviewed
- [x] Dependencies updated
- [x] Backup verification passed

## Key Metrics:
- Uptime: 99.9%
- Average response time: 250ms
- Total users served: 150
- Error rate: 0.1%

## Issues Found:
- None critical

## Recommendations:
- Consider upgrading to Python 3.11
- Monitor Google Sheets API quota usage

## Next Maintenance: $(date -d "+1 month" +%Y-%m-%d)
EOF
```

### Квартальное Обслуживание

#### Глубокий Анализ
```bash
# Анализ трендов за 3 месяца
python scripts/quarterly_analysis.py

# Проверка безопасности
# - Обновление всех зависимостей
# - Аудит безопасности кода
# - Проверка SSL сертификатов
# - Анализ логов на подозрительную активность

# Планирование улучшений
# - Анализ обратной связи пользователей
# - Планирование новых функций
# - Оптимизация производительности
```

---

## 🔐 Безопасность и Compliance

### Регулярные Проверки Безопасности

#### Аудит Доступа
```bash
# Проверка файловых разрешений
find /opt/serebro-telegram-bot -type f -perm /o+w -ls

# Проверка открытых портов
netstat -tuln | grep :8080

# Анализ логов на подозрительную активность
grep -i "attack\|malicious\|injection" logs/serebro_bot.log
```

#### Обновления Безопасности
```bash
# Обновление системных пакетов
sudo apt update && sudo apt upgrade -y

# Проверка уязвимостей в Python пакетах
pip-audit

# Обновление Docker образов
docker-compose pull
docker-compose up -d
```

---

## 📞 Контакты и Эскалация

### Уровни Поддержки

#### Level 1: Автоматическое Восстановление
- Скрипт `monitor-beget.sh`
- Автоматический перезапуск сервисов
- Базовые проверки здоровья системы

#### Level 2: Администратор Системы
- Ручная диагностика проблем
- Выполнение процедур восстановления
- Анализ логов и метрик

#### Level 3: Разработчик/Архитектор
- Сложные технические проблемы
- Изменения в коде
- Архитектурные решения

### Процедура Эскалации
1. **Автоматические алерты** → Мониторинг система
2. **Критические ошибки** → Немедленное уведомление админа
3. **Продолжительные проблемы** → Эскалация к разработчику
4. **Архитектурные изменения** → Планирование и согласование

---

**Этот гайд обеспечивает надежную работу системы 24/7 при минимальных затратах на обслуживание.**
