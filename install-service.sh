#!/bin/bash

# Скрипт установки сервиса Serebro Bot на сервере
# Запускать с правами root: sudo ./install-service.sh

echo "🤖 Установка сервиса Serebro Bot..."

# Остановить существующие процессы
echo "⏹️  Остановка существующих процессов..."
pkill -f "python.*main.py" || true
sleep 2

# Скопировать сервис-файл
echo "📋 Копирование сервис-файла..."
cp /home/artem/serebro-telegram-bot/serebro-bot-current.service /etc/systemd/system/serebro-bot.service

# Перезагрузить systemd
echo "🔄 Перезагрузка systemd..."
systemctl daemon-reload

# Включить автозапуск
echo "✅ Включение автозапуска..."
systemctl enable serebro-bot

# Запустить сервис
echo "🚀 Запуск сервиса..."
systemctl start serebro-bot

# Проверить статус
echo "📊 Статус сервиса:"
systemctl status serebro-bot --no-pager

echo ""
echo "🎉 Установка завершена!"
echo ""
echo "📋 Полезные команды:"
echo "  sudo systemctl status serebro-bot     # Проверить статус"
echo "  sudo systemctl restart serebro-bot    # Перезапустить"
echo "  sudo systemctl stop serebro-bot       # Остановить"
echo "  sudo journalctl -u serebro-bot -f     # Смотреть логи"
echo ""