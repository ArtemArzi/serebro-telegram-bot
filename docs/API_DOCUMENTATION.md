# API Documentation - Serebro Telegram Bot

## 📋 Обзор

Этот документ описывает все API интеграции, используемые в Serebro Telegram Bot, включая Telegram Bot API и Google Sheets API.

---

## 🤖 Telegram Bot API

### Основные Методы

#### Message Handlers
```python
@router.message(CommandStart())
async def command_start_handler(message: Message, state: FSMContext)
```
**Описание:** Обработчик команды `/start`  
**Параметры:** 
- `message: Message` - объект сообщения Telegram
- `state: FSMContext` - контекст состояния FSM

#### Callback Query Handlers  
```python
@router.callback_query(F.data == CallbackData.UPLOAD_MEDIA)
async def callback_upload_media(callback: CallbackQuery, state: FSMContext)
```
**Описание:** Обработчик inline кнопок  
**Параметры:**
- `callback: CallbackQuery` - объект callback query
- `state: FSMContext` - контекст состояния FSM

#### Media Handlers
```python
@router.message(StateFilter(UploadStates.waiting_for_media), F.photo)
async def handle_photo_upload(message: Message, state: FSMContext)
```
**Описание:** Обработчик загрузки фотографий  
**Поддерживаемые типы:**
- `F.photo` - сжатые фотографии
- `F.video` - сжатые видео
- `F.document` - документы (высокое качество)

### Media Group Processing
```python
async def process_media_group(media_group_id: str, timeout: float = 3.0)
```
**Описание:** Группировка медиафайлов, отправленных одновременно  
**Параметры:**
- `media_group_id: str` - уникальный ID группы
- `timeout: float` - таймаут ожидания (3 сек)

### Forward Media Function
```python
async def forward_media_to_admin(bot, photos: list, videos: list, name: str, salon: str, master_category: str, user_id: int)
```
**Описание:** Пересылка медиафайлов в админ-чат  
**Параметры:**
- `bot` - экземпляр бота
- `photos: list` - список фотографий
- `videos: list` - список видео  
- `name: str` - имя пользователя
- `salon: str` - название салона
- `master_category: str` - категория мастера
- `user_id: int` - ID пользователя

**Поведение:**
1. Отправляет описание отдельным сообщением
2. Для документов использует `send_document`
3. Для обычных медиа использует `send_photo`/`send_video`
4. Группы отправляются через `send_media_group`

---

## 📊 Google Sheets API

### Service Configuration
```python
class GoogleSheetsService:
    def __init__(self):
        self.credentials = service_account.Credentials.from_service_account_file(
            'service_account.json',
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        self.service = build('sheets', 'v4', credentials=self.credentials)
        self.sheet_id = settings.GOOGLE_SPREADSHEET_ID
```

### Core Methods

#### Add User Data
```python
async def add_upload_record(self, name: str, salon: str, master_category: str,
                            photo_count: int, video_count: int, telegram_id: int) -> dict
```
**Описание:** Добавление данных пользователя в таблицу  
**Параметры:**
- `user_id: int` - Telegram ID пользователя
- `name: str` - имя и фамилия
- `salon: str` - название салона
- `master_category: str` - категория мастера
- `photo_count: int` - количество фото
- `video_count: int` - количество видео

**Возвращает:**
```python
{
    'success': bool,
    'row_number': int,
    'error': str  # если success = False
}
```

**Google Sheets Structure:**
| Column A | Column B | Column C | Column D | Column E | Column F | Column G | Column H |
|----------|----------|----------|----------|----------|----------|----------|----------|
| Name | Salon | Master Category | Date | Photo Count | Video Count | Score | Telegram ID |

#### Get User Statistics
```python
async def get_user_stats(self, user_id: int) -> dict
```
**Описание:** Получение статистики пользователя за текущий месяц  
**Параметры:**
- `user_id: int` - Telegram ID пользователя

**Возвращает:**
```python
{
    'total_photos': int,
    'total_videos': int, 
    'upload_count': int,
    'month': int,
    'year': int,
    'user_id': int
}
```

**Логика поиска:**
1. Получает все строки из таблицы
2. Фильтрует по `telegram_id` в колонке H
3. Фильтрует по текущему месяцу в дате (колонка D)
4. Суммирует значения по всем найденным записям

#### Get Monthly Report
```python
async def get_monthly_report(self, month: int = None, year: int = None) -> dict
```
**Описание:** Генерация отчета по всем пользователям за месяц  
**Параметры:**
- `month: int` - месяц (по умолчанию текущий)
- `year: int` - год (по умолчанию текущий)

**Возвращает:**
```python
{
    'total_users': int,
    'total_uploads': int,
    'total_photos': int,
    'total_videos': int,
    'users': [
        {
            'name': str,
            'salon': str,
            'master_category': str,
            'photos': int,
            'videos': int,
            'uploads': int
        }
    ],
    'salons': {
        'salon_name': {
            'users': int,
            'photos': int,
            'videos': int,
            'uploads': int
        }
    }
}
```

### Error Handling
```python
try:
    result = service.spreadsheets().values().get(
        spreadsheetId=sheet_id,
        range='A:H'
    ).execute()
except HttpError as error:
    logger.error(f"Google Sheets API error: {error}")
    return {'success': False, 'error': str(error)}
```

**Типичные Ошибки:**
- `HttpError 403` - Недостаточно прав доступа
- `HttpError 404` - Таблица не найдена  
- `HttpError 429` - Превышен лимит запросов
- `ConnectionError` - Проблемы с сетью

---

## 🔧 FSM States API

### State Definitions
```python
class UploadStates(StatesGroup):
    waiting_for_media = State()     # Ожидание медиафайлов
    waiting_for_salon = State()     # Выбор салона
    waiting_for_master_category = State()  # Выбор категории мастера
    waiting_for_name = State()      # Ввод имени
    confirming_upload = State()     # Подтверждение данных
```

### State Data Keys
```python
class StateData:
    PHOTOS = "photos"               # список фотографий
    VIDEOS = "videos"               # список видео
    PHOTO_COUNT = "photo_count"     # счетчик фото
    VIDEO_COUNT = "video_count"     # счетчик видео
    SALON = "salon"                 # выбранный салон
    MASTER_CATEGORY = "master_category"  # выбранная категория мастера
    USER_NAME = "user_name"         # введенное имя
```

### State Management
```python
# Установка состояния
await state.set_state(UploadStates.waiting_for_media)

# Сохранение данных
await state.update_data(photos=photos_list)

# Получение данных
data = await state.get_data()
photos = data.get(StateData.PHOTOS, [])

# Очистка состояния
await state.clear()
```

---

## 🎛️ Keyboards API

### Inline Keyboards
```python
class Keyboards:
    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        """Главное меню бота"""
        
    @staticmethod  
    def salon_selection() -> InlineKeyboardMarkup:
        """Выбор салона"""
        
    @staticmethod
    def media_upload_progress() -> InlineKeyboardMarkup:
        """Управление загрузкой медиа"""
        
    @staticmethod
    def upload_confirmation(photos: int, videos: int, name: str, salon: str) -> InlineKeyboardMarkup:
        """Подтверждение загрузки"""
```

### Callback Data Constants
```python
class CallbackData:
    # Основные действия
    UPLOAD_MEDIA = "upload_media"
    SHOW_STATS = "show_stats"
    MAIN_MENU = "main_menu"
    
    # Управление медиа
    CONTINUE_UPLOAD = "continue_upload"
    SHOW_UPLOADED = "show_uploaded"
    CANCEL_UPLOAD = "cancel_upload"
    
    # Салоны
    SALON_SEREBRO_MITINO = "salon_serebro_mitino"
    SALON_SEREBRO_TUSHINO = "salon_serebro_tushino"
    SALON_SEREBRO_SVIBLOVO = "salon_serebro_sviblovo"
    
    # Подтверждение
    CONFIRM_UPLOAD = "confirm_upload"
    EDIT_NAME = "edit_name"
    EDIT_MASTER_CATEGORY = "edit_master_category"
    EDIT_SALON = "edit_salon"
```

---

## 🔄 Data Flow

### Upload Process Flow
1. **Start** → User clicks "Загрузить работы"
2. **Media State** → `waiting_for_media` + media collection
3. **Salon State** → `waiting_for_salon` + salon selection  
4. **Category State** → `waiting_for_master_category` + master category selection
5. **Name State** → `waiting_for_name` + name input
6. **Confirm State** → `confirming_upload` + data review
7. **Save** → Google Sheets API call
8. **Forward** → Media files to admin chat
9. **Complete** → State cleared + success message

### Statistics Request Flow
1. **Request** → User clicks "Моя статистика"
2. **API Call** → `get_user_stats(user_id)`
3. **Google Sheets** → Data filtering and aggregation
4. **Response** → Formatted statistics message
5. **Display** → User sees monthly report

---

## 🛡️ Security & Rate Limiting

### API Rate Limits
- **Telegram Bot API:** 30 сообщений/сек на чат
- **Google Sheets API:** 100 запросов/100 сек на пользователя
- **Document Upload:** 50MB максимальный размер файла

### Error Recovery
```python
async def retry_api_call(func, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            await asyncio.sleep(2 ** attempt)  # exponential backoff
```

### Input Validation
```python
def validate_user_input(text: str) -> bool:
    """Валидация пользовательского ввода"""
    if not text or len(text.strip()) == 0:
        return False
    if len(text) > 100:  # максимальная длина
        return False
    # Дополнительные проверки...
    return True
```

---

## 📝 Logging & Monitoring

### Structured Logging
```python
logger.info(f"User {user_id} uploaded {photo_count} photos, {video_count} videos")
logger.warning(f"Failed to get stats for user {user_id}: {error}")
logger.error(f"Google Sheets API error: {error}")
```

### Performance Metrics
- Время отклика API (Google Sheets)
- Использование памяти при обработке медиа
- Количество активных FSM состояний
- Частота ошибок API

---

**Эта документация покрывает все API интеграции проекта и может использоваться для дальнейшей разработки и поддержки.**
