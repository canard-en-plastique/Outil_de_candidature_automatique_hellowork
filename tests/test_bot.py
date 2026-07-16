import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import config_prod
from bot_prod_final import HelloWorkAutoApplyBot


class BotStateTests(unittest.TestCase):
    def test_record_success_updates_count_and_history(self):
        with tempfile.TemporaryDirectory() as directory:
            history_path = Path(directory) / "history.json"
            with patch.object(config_prod, "HISTORY_PATH", history_path):
                bot = HelloWorkAutoApplyBot(initialize_driver=False)
                bot.record_success("https://example.test/job/1")

            self.assertEqual(bot.jobs_applied_count, 1)
            self.assertEqual(
                json.loads(history_path.read_text(encoding="utf-8")),
                ["https://example.test/job/1"],
            )

    def test_load_history_ignores_invalid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            history_path = Path(directory) / "history.json"
            history_path.write_text("{invalid", encoding="utf-8")
            with patch.object(config_prod, "HISTORY_PATH", history_path):
                bot = HelloWorkAutoApplyBot(initialize_driver=False)

            self.assertEqual(bot.applied_links, set())

    def test_authentication_detected_from_populated_account_email(self):
        bot = HelloWorkAutoApplyBot(initialize_driver=False)
        bot.driver = MagicMock()
        bot.driver.current_url = "https://www.hellowork.com/fr-fr/"

        account_email = MagicMock()
        account_email.text = "candidate@example.test"

        def elements(by, selector):
            if "data-from-account-data-copy-value" in selector:
                return [account_email]
            return []

        bot.driver.find_elements.side_effect = elements
        self.assertTrue(bot.is_authenticated())

    def test_login_form_is_not_authenticated(self):
        bot = HelloWorkAutoApplyBot(initialize_driver=False)
        bot.driver = MagicMock()
        bot.driver.current_url = (
            "https://www.hellowork.com/fr-fr/candidat/connexion-inscription.html"
        )

        visible_field = MagicMock()
        visible_field.is_displayed.return_value = True

        def elements(by, selector):
            if selector in {"email2", "password2"}:
                return [visible_field]
            return []

        bot.driver.find_elements.side_effect = elements
        self.assertFalse(bot.is_authenticated())


if __name__ == "__main__":
    unittest.main()
