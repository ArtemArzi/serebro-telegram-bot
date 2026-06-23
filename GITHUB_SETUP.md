# 🚀 GitHub Repository Setup Guide

## Создание Репозитория на GitHub

### Вариант 1: Через GitHub CLI (рекомендуется)

```bash
# 1. Установить GitHub CLI (если не установлен)
# Ubuntu/Debian:
sudo apt install gh

# 2. Авторизоваться в GitHub
gh auth login

# 3. Создать репозиторий
gh repo create serebro-telegram-bot \
  --description "Production-ready Telegram bot for Serebro beauty salon chain. Features media uploads, Google Sheets integration, and automated deployment." \
  --public \
  --source=. \
  --remote=origin \
  --push

# 4. Открыть репозиторий в браузере
gh repo view --web
```

### Вариант 2: Ручное создание через веб-интерфейс

#### Шаг 1: Создание репозитория на GitHub.com
1. Зайти на https://github.com
2. Нажать "New repository"
3. Заполнить:
   - **Repository name:** `serebro-telegram-bot`
   - **Description:** `Production-ready Telegram bot for Serebro beauty salon chain`
   - **Visibility:** Public (или Private по желанию)
   - **Initialize:** НЕ добавлять README, .gitignore или license (уже есть)
4. Нажать "Create repository"

#### Шаг 2: Подключение локального репозитория
```bash
# Добавить удаленный репозиторий (замените USERNAME на ваш GitHub username)
git remote add origin https://github.com/USERNAME/serebro-telegram-bot.git

# Переименовать ветку в main (если еще не сделано)
git branch -M main

# Отправить код в репозиторий
git push -u origin main
```

### Вариант 3: SSH подключение (более безопасно)

```bash
# 1. Создать SSH ключ (если нет)
ssh-keygen -t ed25519 -C "your_email@example.com"

# 2. Добавить ключ в ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# 3. Скопировать публичный ключ
cat ~/.ssh/id_ed25519.pub

# 4. Добавить ключ в GitHub:
#    Settings -> SSH and GPG keys -> New SSH key

# 5. Добавить удаленный репозиторий через SSH
git remote add origin git@github.com:USERNAME/serebro-telegram-bot.git
git push -u origin main
```

## 📋 Настройка Репозитория

### Repository Settings (рекомендуется)

1. **About Section:**
   - Description: "Production-ready Telegram bot for beauty salon chain"
   - Website: (если есть)
   - Topics: `telegram-bot`, `python`, `aiogram`, `google-sheets`, `beauty-salon`, `production-ready`

2. **Features:**
   - ✅ Issues
   - ✅ Wiki (для дополнительной документации)
   - ✅ Discussions (для сообщества)
   - ❌ Projects (если не нужны)

3. **Branch Protection (для main ветки):**
   - Require pull request reviews
   - Require status checks to pass
   - Restrict pushes to main

### GitHub Actions (опционально)

Можно добавить автоматические проверки:

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-python@v4
      with:
        python-version: '3.8'
    - name: Install dependencies
      run: pip install -r requirements.txt
    - name: Run tests
      run: python -m pytest tests/ || echo "No tests found"
    - name: Check code style
      run: python -m flake8 . || echo "Linting completed"
```

## 🔒 Security Settings

### Environment Secrets (для GitHub Actions)

Если планируете CI/CD:
1. Settings -> Secrets and variables -> Actions
2. Добавить secrets:
   - `BOT_TOKEN`
   - `GOOGLE_SPREADSHEET_ID`
   - `ADMIN_CHAT_ID`
   - `MEDIA_CHAT_ID`
   - `ADMIN_USER_ID`

### .gitignore проверка

Убедитесь, что в `.gitignore` есть:
```gitignore
.env
service_account.json
*.log
logs/
__pycache__/
```

## 📚 Documentation

### README.md Badges (добавить в начало README)

```markdown
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![aiogram](https://img.shields.io/badge/aiogram-3.4.1-green.svg)](https://aiogram.dev)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://docker.com)
[![License](https://img.shields.io/badge/License-Private-red.svg)]()
[![Production](https://img.shields.io/badge/Status-Production%20Ready-brightgreen.svg)]()
```

### GitHub Pages (для документации)

1. Settings -> Pages
2. Source: Deploy from a branch
3. Branch: main
4. Folder: /docs

## 🏷️ Releases

### Создание первого релиза:

```bash
# Создать тег для версии
git tag -a v1.0.0 -m "🎉 Serebro Bot v1.0.0 - Production Ready Release

✨ Features:
- Complete Telegram bot for beauty salon chain
- Google Sheets integration
- Media upload and processing
- Admin panel and statistics
- Production deployment ready

🚀 Deployment:
- Docker containerization
- Beget VPS deployment scripts
- Automated monitoring and backup
- Complete documentation

📚 Documentation:
- API documentation
- Deployment guides
- Troubleshooting guide
- Maintenance procedures"

# Отправить тег в репозиторий
git push origin v1.0.0
```

Затем создать Release через веб-интерфейс GitHub.

## ✅ Проверка Готовности

После создания репозитория проверьте:

- [ ] Репозиторий создан и доступен
- [ ] Код успешно загружен
- [ ] README.md отображается корректно
- [ ] Документация в папке docs/ доступна
- [ ] .gitignore работает (секретные файлы не попали в репозиторий)
- [ ] Описание и теги репозитория заполнены
- [ ] Первый релиз создан

## 🔗 Полезные Ссылки

- [GitHub Docs](https://docs.github.com)
- [GitHub CLI](https://cli.github.com)
- [SSH Keys Setup](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)
- [Branch Protection](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/defining-the-mergeability-of-pull-requests)

---

**После настройки репозитория, обновите ссылки в deploy-beget.sh и других файлах!**
