import unittest
from datetime import datetime

from config.settings import settings
from services.google_sheets import GoogleSheetsService
from services.report_generator import MonthlyReportGenerator
from utils.keyboards import CallbackData, Keyboards
from utils.states import StateData, StateTransitions, UploadStates


class MasterCategoryKeyboardTests(unittest.TestCase):
    def test_master_category_keyboard_uses_configured_categories(self):
        keyboard = Keyboards.master_category_selection()

        category_buttons = keyboard.inline_keyboard[: len(settings.MASTER_CATEGORIES)]
        button_texts = [row[0].text for row in category_buttons]
        callback_values = [row[0].callback_data for row in category_buttons]

        self.assertEqual(
            button_texts,
            [f"🏷️ {category}" for category in settings.MASTER_CATEGORIES],
        )
        self.assertEqual(
            callback_values,
            [f"master_category_{index}" for index, _ in enumerate(settings.MASTER_CATEGORIES)],
        )
        self.assertEqual(
            keyboard.inline_keyboard[-1][0].callback_data,
            CallbackData.BACK_TO_SALON,
        )

    def test_master_category_callback_helpers_parse_and_validate(self):
        self.assertTrue(CallbackData.is_master_category_callback("master_category_2"))
        self.assertFalse(CallbackData.is_master_category_callback("salon_2"))
        self.assertEqual(
            CallbackData.parse_master_category_callback("master_category_2"),
            2,
        )


class MasterCategoryStateTests(unittest.TestCase):
    def test_upload_flow_has_category_step_between_salon_and_name(self):
        self.assertTrue(hasattr(UploadStates, "waiting_for_master_category"))
        self.assertEqual(StateData.MASTER_CATEGORY, "master_category")
        self.assertIn(
            UploadStates.waiting_for_master_category,
            StateTransitions.ALLOWED_TRANSITIONS[UploadStates.waiting_for_salon],
        )
        self.assertIn(
            UploadStates.waiting_for_name,
            StateTransitions.ALLOWED_TRANSITIONS[UploadStates.waiting_for_master_category],
        )


class GoogleSheetsMasterCategoryTests(unittest.TestCase):
    def test_upload_row_places_master_category_after_salon(self):
        service = GoogleSheetsService()

        row = service._build_upload_row(
            name="Анна Иванова",
            salon="Энтузиастов 14",
            master_category="VIP МАСТЕР",
            photo_count=2,
            video_count=1,
            telegram_id=123456,
            upload_date=datetime(2026, 6, 23, 12, 30, 0),
        )

        self.assertEqual(
            row,
            [
                "Анна Иванова",
                "Энтузиастов 14",
                "VIP МАСТЕР",
                "2026-06-23 12:30:00",
                2,
                1,
                "",
                123456,
            ],
        )

    def test_parse_upload_row_supports_new_and_legacy_schemas(self):
        service = GoogleSheetsService()

        new_row = service._parse_upload_row(
            [
                "Анна Иванова",
                "Энтузиастов 14",
                "VIP МАСТЕР",
                "2026-06-23 12:30:00",
                "2",
                "1",
                "5",
                "123456",
            ]
        )
        legacy_row = service._parse_upload_row(
            [
                "Анна Иванова",
                "Энтузиастов 14",
                "2026-06-23 12:30:00",
                "2",
                "1",
                "5",
                "123456",
            ]
        )

        self.assertEqual(new_row["master_category"], "VIP МАСТЕР")
        self.assertEqual(new_row["date"], "2026-06-23 12:30:00")
        self.assertEqual(new_row["telegram_id"], 123456)
        self.assertEqual(legacy_row["master_category"], "")
        self.assertEqual(legacy_row["date"], "2026-06-23 12:30:00")
        self.assertEqual(legacy_row["telegram_id"], 123456)


class MonthlyReportMasterCategoryTests(unittest.IsolatedAsyncioTestCase):
    async def test_report_includes_master_category_statistics(self):
        generator = MonthlyReportGenerator(sheets_service=None)

        report = await generator._process_report_data(
            {
                "total_uploads": 2,
                "total_photos": 5,
                "total_videos": 1,
                "total_score": 4,
                "users": [
                    {
                        "name": "Анна Иванова",
                        "salon": "Энтузиастов 14",
                        "master_category": "VIP МАСТЕР",
                        "telegram_id": 123456,
                        "uploads": 2,
                        "photos": 5,
                        "videos": 1,
                        "score": 4,
                    }
                ],
            },
            month=6,
            year=2026,
        )

        self.assertEqual(report.category_stats, {"VIP МАСТЕР": 2})
        self.assertIn("VIP МАСТЕР", generator.format_monthly_report(report))


if __name__ == "__main__":
    unittest.main()
