import unittest

from config.settings import settings
from utils.keyboards import CallbackData, Keyboards


class SalonConfigurationTests(unittest.TestCase):
    def test_self_lab_replaces_old_enthusiasts_address(self):
        self.assertIn("SELF LAB", settings.SALONS)
        self.assertNotIn("Энтузиастов 14", settings.SALONS)

        keyboard = Keyboards.salon_selection()
        button_texts = [row[0].text for row in keyboard.inline_keyboard]
        callback_values = [
            row[0].callback_data
            for row in keyboard.inline_keyboard
            if row[0].callback_data.startswith(CallbackData.SALON_PREFIX)
        ]

        self.assertIn("📍 SELF LAB", button_texts)
        self.assertNotIn("📍 Энтузиастов 14", button_texts)
        self.assertEqual(
            callback_values,
            [f"{CallbackData.SALON_PREFIX}{index}" for index, _ in enumerate(settings.SALONS)],
        )


if __name__ == "__main__":
    unittest.main()
