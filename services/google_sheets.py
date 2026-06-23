"""
Google Sheets integration service for Serebro Telegram Bot
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import json

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from config.settings import settings
from utils.logging_config import BotLoggers

logger = BotLoggers.get_service_logger("google_sheets")

class GoogleSheetsService:
    """Service for interacting with Google Sheets API"""

    HEADERS = [
        "Имя Фамилия",
        "Адрес салона",
        "Категория мастера",
        "Дата",
        "Количество фото",
        "Количество видео",
        "Баллы",
        "Telegram ID"
    ]

    LEGACY_HEADERS = [
        "Имя Фамилия",
        "Адрес салона",
        "Дата",
        "Количество фото",
        "Количество видео",
        "Баллы",
        "Telegram ID"
    ]
    
    def __init__(self):
        self.service = None
        self.spreadsheet_id = settings.GOOGLE_SPREADSHEET_ID
        self.sheet_name = settings.GOOGLE_SHEET_NAME
        self.credentials = None
        
    async def initialize(self):
        """Initialize Google Sheets service"""
        try:
            # Load service account credentials
            self.credentials = Credentials.from_service_account_file(
                settings.GOOGLE_CREDENTIALS_FILE,
                scopes=['https://www.googleapis.com/auth/spreadsheets']
            )
            
            # Build the service
            self.service = build('sheets', 'v4', credentials=self.credentials)
            
            logger.info("Google Sheets service initialized successfully")
            
            # Ensure headers exist
            await self._ensure_headers()
            
        except FileNotFoundError:
            logger.error(f"Service account file not found: {settings.GOOGLE_CREDENTIALS_FILE}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize Google Sheets service: {e}")
            raise
    
    async def _ensure_sheet_exists(self):
        """Ensure the sheet exists, create if necessary"""
        try:
            # Get spreadsheet metadata to check existing sheets
            spreadsheet = await self._execute_request(
                self.service.spreadsheets().get(
                    spreadsheetId=self.spreadsheet_id
                )
            )
            
            # Check if our target sheet exists
            existing_sheets = [sheet['properties']['title'] for sheet in spreadsheet['sheets']]
            
            if self.sheet_name not in existing_sheets:
                logger.info(f"Sheet '{self.sheet_name}' not found. Creating new sheet...")
                
                # Create new sheet
                requests = [{
                    'addSheet': {
                        'properties': {
                            'title': self.sheet_name
                        }
                    }
                }]
                
                await self._execute_request(
                    self.service.spreadsheets().batchUpdate(
                        spreadsheetId=self.spreadsheet_id,
                        body={'requests': requests}
                    )
                )
                
                logger.info(f"Created new sheet: {self.sheet_name}")
            else:
                logger.info(f"Sheet '{self.sheet_name}' exists")
                
        except HttpError as e:
            if e.resp.status == 404:
                logger.error(f"Spreadsheet not found: {self.spreadsheet_id}")
                raise Exception(f"Google Spreadsheet not found. Please check GOOGLE_SPREADSHEET_ID in settings.")
            else:
                logger.error(f"HTTP error checking sheet existence: {e}")
                raise
        except Exception as e:
            logger.error(f"Failed to ensure sheet exists: {e}")
            raise

    async def _ensure_headers(self):
        """Ensure the spreadsheet has proper headers"""
        try:
            # First ensure the sheet exists
            await self._ensure_sheet_exists()
            
            # Check if headers exist
            result = await self._execute_request(
                self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A1:H1"
                )
            )
            
            values = result.get('values', [])
            current_headers = values[0] if values else []

            if current_headers == self.HEADERS:
                logger.info("Headers already exist in spreadsheet")
                return

            if current_headers == self.LEGACY_HEADERS:
                await self._insert_master_category_column()
            
            # If no headers or incomplete headers, add them
            await self._execute_request(
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A1:H1",
                    valueInputOption='RAW',
                    body={'values': [self.HEADERS]}
                )
            )

            logger.info("Headers added or updated in spreadsheet")
            
        except Exception as e:
            logger.error(f"Failed to ensure headers: {e}")
            # Continue execution even if headers fail

    async def _insert_master_category_column(self):
        """Insert category column into legacy sheets before the date column"""
        spreadsheet = await self._execute_request(
            self.service.spreadsheets().get(
                spreadsheetId=self.spreadsheet_id
            )
        )

        target_sheet = next(
            sheet for sheet in spreadsheet['sheets']
            if sheet['properties']['title'] == self.sheet_name
        )
        sheet_id = target_sheet['properties']['sheetId']

        await self._execute_request(
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body={
                    'requests': [
                        {
                            'insertDimension': {
                                'range': {
                                    'sheetId': sheet_id,
                                    'dimension': 'COLUMNS',
                                    'startIndex': 2,
                                    'endIndex': 3
                                },
                                'inheritFromBefore': False
                            }
                        }
                    ]
                }
            )
        )

        logger.info("Inserted master category column into legacy spreadsheet")
    
    async def _execute_request(self, request):
        """Execute Google Sheets API request in thread pool"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, request.execute)

    def _build_upload_row(
        self,
        name: str,
        salon: str,
        master_category: str,
        photo_count: int,
        video_count: int,
        telegram_id: int,
        upload_date: datetime
    ) -> List[Any]:
        """Build a spreadsheet row using the current A:H upload schema"""
        return [
            name,
            salon,
            master_category,
            upload_date.strftime("%Y-%m-%d %H:%M:%S"),
            photo_count,
            video_count,
            "",  # Баллы - будет заполнено вручную
            telegram_id
        ]

    def _parse_upload_row(self, row: List[Any]) -> Optional[Dict[str, Any]]:
        """Parse upload row from current A:H schema or legacy A:G schema"""
        if len(row) >= 8:
            return {
                'name': row[0],
                'salon': row[1],
                'master_category': row[2],
                'date': row[3],
                'photos': self._safe_int_parse(row[4], "photos"),
                'videos': self._safe_int_parse(row[5], "videos"),
                'score': self._safe_int_parse(row[6], "score"),
                'telegram_id': self._safe_int_parse(row[7], "telegram_id")
            }

        if len(row) >= 7:
            return {
                'name': row[0],
                'salon': row[1],
                'master_category': "",
                'date': row[2],
                'photos': self._safe_int_parse(row[3], "photos"),
                'videos': self._safe_int_parse(row[4], "videos"),
                'score': self._safe_int_parse(row[5], "score"),
                'telegram_id': self._safe_int_parse(row[6], "telegram_id")
            }

        return None
    
    async def add_upload_record(self, 
                              name: str,
                              salon: str,
                              master_category: str,
                              photo_count: int,
                              video_count: int,
                              telegram_id: int,
                              upload_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Add a new upload record to the spreadsheet"""
        result = {
            'success': False,
            'error': None,
            'message': ''
        }
        
        try:
            if not self.service:
                await self.initialize()
            
            if upload_date is None:
                upload_date = datetime.now()
            
            # Prepare row data
            row_data = self._build_upload_row(
                name=name,
                salon=salon,
                master_category=master_category,
                photo_count=photo_count,
                video_count=video_count,
                telegram_id=telegram_id,
                upload_date=upload_date
            )
            
            # Find next available row to ensure correct column placement
            # This fixes the issue where append() was placing data in columns G-M instead of A-G
            current_data = await self._execute_request(
                self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A:A"  # Get all data in column A to count rows
                )
            )
            
            current_rows = len(current_data.get('values', []))
            next_row = current_rows + 1
            
            # Use update with specific range instead of append to ensure correct placement
            specific_range = f"{self.sheet_name}!A{next_row}:H{next_row}"
            
            api_result = await self._execute_request(
                self.service.spreadsheets().values().update(
                    spreadsheetId=self.spreadsheet_id,
                    range=specific_range,
                    valueInputOption='RAW',
                    body={'values': [row_data]}
                )
            )
            
            logger.info(
                f"Added upload record for user {telegram_id}: {name} from {salon}, "
                f"category={master_category}"
            )
            result['success'] = True
            result['message'] = 'Record successfully added to Google Sheets'
            return result
            
        except HttpError as e:
            error_msg = f"HTTP error adding upload record: {e}"
            if e.resp.status == 404:
                error_msg = "Google Spreadsheet or sheet not found. Please check configuration."
            elif e.resp.status == 403:
                error_msg = "Access denied to Google Spreadsheet. Please check permissions."
            elif e.resp.status == 400:
                error_msg = f"Invalid request to Google Sheets: {e.error_details if hasattr(e, 'error_details') else str(e)}"
            
            logger.error(error_msg)
            result['error'] = error_msg
            result['message'] = 'Failed to add record to Google Sheets'
            return result
            
        except Exception as e:
            error_msg = f"Unexpected error adding upload record: {e}"
            logger.error(error_msg)
            result['error'] = error_msg
            result['message'] = 'Failed to add record due to unexpected error'
            return result
    
    async def get_user_stats(self, telegram_id: int, month: Optional[int] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """Get user statistics for current month"""
        try:
            if not self.service:
                await self.initialize()
            
            # Use current month/year if not specified
            now = datetime.now()
            if month is None:
                month = now.month
            if year is None:
                year = now.year
            
            logger.info(f"Getting stats for user {telegram_id} for {month}/{year}")
            
            # First ensure the sheet exists
            await self._ensure_sheet_exists()
            
            # Get all data from spreadsheet
            result = await self._execute_request(
                self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A:H"
                )
            )
            
            values = result.get('values', [])
            logger.info(f"Retrieved {len(values)} rows from spreadsheet")
            
            if len(values) <= 1:  # Only headers or empty
                logger.info("No data rows found in spreadsheet")
                return self._get_empty_stats(telegram_id, month, year)
            
            # Skip header row
            rows = values[1:]
            
            total_photos = 0
            total_videos = 0
            total_score = 0
            upload_count = 0
            processed_rows = 0
            matching_user_rows = 0
            matching_date_rows = 0
            
            for row_idx, row in enumerate(rows):
                row_data = self._parse_upload_row(row)
                if row_data is None:
                    logger.warning(f"Row {row_idx + 2} has insufficient columns: {len(row)}")
                    continue
                
                processed_rows += 1
                
                try:
                    # Check if this row belongs to the user
                    row_telegram_id = row_data['telegram_id']
                    if row_telegram_id == 0:
                        continue

                    if row_telegram_id != telegram_id:
                        continue
                    
                    matching_user_rows += 1
                    logger.debug(f"Found row for user {telegram_id}: {row}")
                    
                    # Parse date with multiple format support
                    date_str = str(row_data['date']).strip() if row_data['date'] else ""
                    if not date_str:
                        logger.warning(f"Empty date in row {row_idx + 2}")
                        continue
                    
                    upload_date = self._parse_date(date_str)
                    if upload_date is None:
                        logger.warning(f"Could not parse date '{date_str}' in row {row_idx + 2}")
                        continue
                    
                    # Check if the date is in the target month/year
                    if upload_date.month != month or upload_date.year != year:
                        logger.debug(f"Date {upload_date} not in target month {month}/{year}")
                        continue
                    
                    matching_date_rows += 1
                    logger.debug(
                        f"Processing data for {upload_date}: photos={row_data['photos']}, "
                        f"videos={row_data['videos']}, score={row_data['score']}"
                    )
                    
                    # Count photos and videos
                    photos = row_data['photos']
                    videos = row_data['videos']
                    score = row_data['score']
                    
                    total_photos += photos
                    total_videos += videos
                    total_score += score
                    upload_count += 1
                    
                    logger.debug(f"Added to totals: photos+{photos}, videos+{videos}, score+{score}")
                    
                except (ValueError, IndexError) as e:
                    logger.warning(f"Skipping invalid row {row_idx + 2}: {row} - {e}")
                    continue
            
            logger.info(f"Stats calculation complete for user {telegram_id}: "
                       f"processed {processed_rows} rows, "
                       f"found {matching_user_rows} for user, "
                       f"found {matching_date_rows} for target month")
            
            result_stats = {
                'total_photos': total_photos,
                'total_videos': total_videos,
                'total_score': total_score,
                'upload_count': upload_count,
                'year': year,
                'telegram_id': telegram_id
            }
            
            logger.info(f"Final stats for user {telegram_id}: {result_stats}")
            return result_stats
            
        except HttpError as e:
            logger.error(f"HTTP error getting user stats: {e}")
            if e.resp.status == 404:
                logger.warning("Sheet or spreadsheet not found, returning empty stats")
            return self._get_empty_stats(telegram_id, month, year)
        except Exception as e:
            logger.error(f"Error getting user stats: {e}")
            return self._get_empty_stats(telegram_id, month, year)
    
    def _get_empty_stats(self, telegram_id: int, month: Optional[int] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """Return empty stats structure"""
        now = datetime.now()
        return {
            'total_photos': 0,
            'total_videos': 0,
            'total_score': 0,
            'upload_count': 0,
            'year': year or now.year,
            'telegram_id': telegram_id
        }
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string with multiple format support"""
        # Try different date formats that might be in the spreadsheet
        date_formats = [
            "%Y-%m-%d %H:%M:%S",     # Standard format: "2025-08-02 21:00:00"
            "%Y-%m-%dT%H:%M:%S",     # ISO format: "2025-08-02T21:00:00"
            "%Y-%m-%d",              # Date only: "2025-08-02"
            "%d.%m.%Y %H:%M:%S",     # European format: "02.08.2025 21:00:00"
            "%d.%m.%Y",              # European date only: "02.08.2025"
            "%m/%d/%Y %H:%M:%S",     # US format: "08/02/2025 21:00:00"
            "%m/%d/%Y",              # US date only: "08/02/2025"
        ]
        
        for date_format in date_formats:
            try:
                return datetime.strptime(date_str, date_format)
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date string: '{date_str}' with any known format")
        return None
    
    def _safe_int_parse(self, value: Any, field_name: str) -> int:
        """Safely parse integer value with logging"""
        if not value:
            return 0
        
        value_str = str(value).strip()
        if not value_str:
            return 0
        
        try:
            # Handle case where score might be non-numeric
            if field_name == "score" and not value_str.replace('.', '').replace('-', '').isdigit():
                logger.debug(f"Non-numeric score value: '{value_str}', treating as 0")
                return 0
            
            return int(float(value_str))  # Use float first to handle decimal numbers
        except (ValueError, TypeError):
            logger.warning(f"Could not parse {field_name} value: '{value_str}', using 0")
            return 0
    
    async def get_monthly_report(self, month: Optional[int] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """Generate monthly report for all users"""
        try:
            if not self.service:
                await self.initialize()
            
            if month is None:
                # Get previous month
                now = datetime.now()
                if now.month == 1:
                    month = 12
                    year = now.year - 1
                else:
                    month = now.month - 1
                    year = now.year
            
            if year is None:
                year = datetime.now().year
            
            # First ensure the sheet exists
            await self._ensure_sheet_exists()
            
            # Get all data
            result = await self._execute_request(
                self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A:H"
                )
            )
            
            values = result.get('values', [])
            
            if len(values) <= 1:
                return {
                    'month': month,
                    'year': year,
                    'users': [],
                    'total_uploads': 0,
                    'total_photos': 0,
                    'total_videos': 0,
                    'total_score': 0
                }
            
            # Process data
            users_data = {}
            rows = values[1:]  # Skip headers
            
            logger.info(f"Processing {len(rows)} rows for monthly report {month}/{year}")
            logger.info(f"Raw data rows: {len(values)} total, {len(rows)} data rows")
            
            for row in rows:
                row_data = self._parse_upload_row(row)
                if row_data is None:
                    continue
                
                try:
                    # Parse row data
                    name = row_data['name']
                    salon = row_data['salon']
                    master_category = row_data['master_category']
                    date_str = str(row_data['date']).strip() if row_data['date'] else ""
                    
                    if not date_str:
                        continue
                    
                    # Use improved date parsing
                    upload_date = self._parse_date(date_str)
                    if upload_date is None:
                        logger.warning(f"Could not parse date '{date_str}' in monthly report")
                        continue
                    
                    # Check date
                    if upload_date.month != month or upload_date.year != year:
                        logger.debug(f"Skipping row: date {upload_date.month}/{upload_date.year} doesn't match {month}/{year}")
                        continue
                    
                    logger.debug(f"Processing row: {name} from {salon} on {upload_date.strftime('%d.%m.%Y')}")
                    
                    # Use improved parsing for numbers
                    photos = row_data['photos']
                    videos = row_data['videos']
                    score = row_data['score']
                    telegram_id = row_data['telegram_id']
                    
                    if telegram_id == 0:
                        continue
                    
                    # Group by user
                    if telegram_id not in users_data:
                        users_data[telegram_id] = {
                            'name': name,
                            'salon': salon,
                            'master_category': master_category,
                            'telegram_id': telegram_id,
                            'uploads': 0,
                            'photos': 0,
                            'videos': 0,
                            'score': 0
                        }
                    
                    user_data = users_data[telegram_id]
                    user_data['uploads'] += 1
                    user_data['photos'] += photos
                    user_data['videos'] += videos
                    user_data['score'] += score
                    
                except (ValueError, IndexError) as e:
                    logger.warning(f"Skipping invalid row in report: {row} - {e}")
                    continue
            
            # Calculate totals
            total_uploads = sum(user['uploads'] for user in users_data.values())
            total_photos = sum(user['photos'] for user in users_data.values())
            total_videos = sum(user['videos'] for user in users_data.values())
            total_score = sum(user['score'] for user in users_data.values())
            
            return {
                'month': month,
                'year': year,
                'users': list(users_data.values()),
                'total_uploads': total_uploads,
                'total_photos': total_photos,
                'total_videos': total_videos,
                'total_score': total_score
            }
            
        except Exception as e:
            logger.error(f"Error generating monthly report: {e}")
            return {
                'month': month or datetime.now().month,
                'year': year or datetime.now().year,
                'users': [],
                'total_uploads': 0,
                'total_photos': 0,
                'total_videos': 0,
                'total_score': 0
            }
    
    async def get_all_user_uploads(self, telegram_id: int) -> List[Dict[str, Any]]:
        """Get all uploads for a specific user"""
        try:
            if not self.service:
                await self.initialize()
            
            # First ensure the sheet exists
            await self._ensure_sheet_exists()
            
            result = await self._execute_request(
                self.service.spreadsheets().values().get(
                    spreadsheetId=self.spreadsheet_id,
                    range=f"{self.sheet_name}!A:H"
                )
            )
            
            values = result.get('values', [])
            
            if len(values) <= 1:
                return []
            
            uploads = []
            rows = values[1:]  # Skip headers
            
            for row in rows:
                row_data = self._parse_upload_row(row)
                if row_data is None:
                    continue
                
                try:
                    row_telegram_id = row_data['telegram_id']
                    if row_telegram_id != telegram_id:
                        continue
                    
                    upload_data = {
                        'name': row_data['name'],
                        'salon': row_data['salon'],
                        'master_category': row_data['master_category'],
                        'date': row_data['date'],
                        'photos': row_data['photos'],
                        'videos': row_data['videos'],
                        'score': row_data['score'],
                        'telegram_id': row_telegram_id
                    }
                    
                    uploads.append(upload_data)
                    
                except (ValueError, IndexError) as e:
                    logger.warning(f"Skipping invalid upload row: {row} - {e}")
                    continue
            
            return uploads
            
        except Exception as e:
            logger.error(f"Error getting user uploads: {e}")
            return []

# Global service instance
sheets_service = GoogleSheetsService()

# Export service and class
__all__ = ["GoogleSheetsService", "sheets_service"]
