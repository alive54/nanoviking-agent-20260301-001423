import unittest

from nanoviking_agent.telegram_bot import parse_update


class TelegramParseTest(unittest.TestCase):
    def test_parse_update_ok(self) -> None:
        data = {
            "update_id": 10001,
            "message": {
                "chat": {"id": 12345},
                "text": "hello bot",
            },
        }
        upd = parse_update(data)
        self.assertIsNotNone(upd)
        assert upd is not None
        self.assertEqual(upd.update_id, 10001)
        self.assertEqual(upd.chat_id, "12345")
        self.assertEqual(upd.text, "hello bot")

    def test_parse_update_reject_non_text(self) -> None:
        data = {"update_id": 10002, "message": {"chat": {"id": 1}}}
        self.assertIsNone(parse_update(data))


if __name__ == "__main__":
    unittest.main()
