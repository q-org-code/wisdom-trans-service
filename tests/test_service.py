import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wisdom_trans_service as svc


def fake(text, code):
    return f'{code} says "{text}"'


def run(stdin):
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["svc"]), \
         mock.patch.object(sys, "stdin", io.StringIO(stdin)), redirect_stdout(out):
        status = svc.main()
    return status, json.loads(out.getvalue())


@mock.patch.object(svc, "pinyin", lambda t: t)
@mock.patch.object(svc, "google", fake)
class ServiceTest(unittest.TestCase):
    def test_all_four_languages_with_single_quotes(self):
        status, out = run('{"type": "quote", "name": "n", "content": "Hi"}')
        self.assertEqual(status, 0)
        self.assertEqual(out["name"], "n")
        self.assertEqual(out["es_content"], "es says 'Hi'")
        self.assertEqual(out["zh_content"], "zh-CN says 'Hi'")
        self.assertIn("fr_content", out)
        self.assertIn("hi_content", out)
        self.assertNotIn("es_title", out)

    def test_bad_type_fails_that_item_only(self):
        status, out = run('[{"type": "BOOK", "title": "a"}, {"type": "TOPIC", "title": "b"}]')
        self.assertEqual(status, 1)
        self.assertIn("error", out[0])
        self.assertIn("es_title", out[1])

    def test_failed_translation_gives_no_translations(self):
        with mock.patch.object(svc, "google", side_effect=RuntimeError("blocked")):
            status, out = run('{"type": "TOPIC", "title": "a"}')
        self.assertEqual(status, 1)
        self.assertNotIn("es_title", out)

    def test_bad_input(self):
        self.assertEqual(run("junk")[0], 2)


if __name__ == "__main__":
    unittest.main()
