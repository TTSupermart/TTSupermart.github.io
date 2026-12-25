import unittest
from datetime import date, datetime
from unittest.mock import patch

import fetch_weekly_ad as ad


class WeeklyAdTest(unittest.TestCase):
    def test_printed_dates_and_rollover(self):
        self.assertEqual(ad.printed_period("Prices Effective December 17-23, 2026"), (date(2026, 12, 17), date(2026, 12, 23)))
        self.assertEqual(ad.printed_period("Prices Effective December 31–January 6, 2027"), (date(2026, 12, 31), date(2027, 1, 6)))
        self.assertIsNone(ad.printed_period("WK52 Dec20-26, 2026"))
        self.assertIsNone(ad.printed_period("Prices Effective December 17-20, 2026"))
        self.assertEqual(ad.target_ad_period(datetime(2026, 12, 20, 9))[1], date(2026, 12, 17))

    def test_print_date_trumps_name_and_subject(self):
        start, end = date(2026, 12, 17), date(2026, 12, 23)
        candidates = [
            {"subject": "WEB ads week 52", "received_at": 2, "attachments": [("WK51.pdf", b"wrong")]},
            {"subject": "WEB ads for Wk 51", "received_at": 1, "attachments": [("WK51 Dec13-19.pdf", b"right")]},
        ]
        with patch.object(ad, "read_pdf_period", side_effect=[(date(2026, 12, 24), date(2026, 12, 30)), (start, end)]):
            self.assertEqual(ad.select_pdf(candidates, start, end)[0], b"right")

    def test_empty_mailbox_falls_back_and_never_replaces_with_stale(self):
        start, end = date(2026, 12, 17), date(2026, 12, 23)
        with patch.object(ad, "search_mailboxes", return_value=["All Mail", "label"]), patch.object(ad, "list_matching_messages", return_value=[]), patch.object(ad, "select_pdf", side_effect=[None, (b"valid", "subject", "file.pdf")]) as select:
            self.assertEqual(ad.find_ad(None, start, end)[0], b"valid")
            self.assertEqual(select.call_count, 2)
        with patch.object(ad, "search_mailboxes", return_value=["All Mail"]), patch.object(ad, "list_matching_messages", return_value=[]):
            with self.assertRaisesRegex(ad.WeeklyAdError, "not replaced"):
                ad.find_ad(None, start, end)

if __name__ == "__main__":
    unittest.main()
