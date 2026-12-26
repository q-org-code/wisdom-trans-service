import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wisdom_trans_service as svc


def fake(prompt):
    keys = prompt.split("exactly these keys: ")[1].split(".\n")[0].split(", ")
    word = {"hi": "आशा", "zh": "希望"}
    return "> build\n" + json.dumps({k: word.get(k[:2], 'say "Hi"') for k in keys})


def run(stdin, ask=fake):
    out = io.StringIO()
    with mock.patch.object(sys, "argv", ["svc"]), \
         mock.patch.object(svc, "ask_nvidia", ask), \
         mock.patch.object(sys, "stdin", io.StringIO(stdin)), redirect_stdout(out):
        status = svc.main()
    return status, json.loads(out.getvalue())


@mock.patch.object(svc, "pinyin", lambda t: t)
class ServiceTest(unittest.TestCase):
    def test_all_four_languages_with_single_quotes(self):
        status, out = run('{"type": "quote", "name": "n", "content": "Hi"}')
        self.assertEqual(status, 0)
        self.assertEqual(out["name"], "n")
        self.assertEqual(out["es_content"], "say 'Hi'")
        self.assertEqual(out["hi_content"], "आशा")
        self.assertIn("fr_content", out)
        self.assertIn("zh_content", out)
        self.assertNotIn("es_title", out)

    def test_bad_type_fails_that_item_only(self):
        status, out = run('[{"type": "BOOK", "title": "a"}, {"type": "TOPIC", "title": "b"}]')
        self.assertEqual(status, 1)
        self.assertIn("error", out[0])
        self.assertIn("es_title", out[1])

    def test_wrong_script_or_no_json_gives_no_translations(self):
        english = json.dumps({f"{c}_title": "word" for c in svc.LANGUAGES})
        for reply in (english, "sorry"):
            status, out = run('{"type": "TOPIC", "title": "a"}', lambda p: reply)
            self.assertEqual(status, 1)
            self.assertNotIn("es_title", out)

    def test_bad_input(self):
        self.assertEqual(run("junk")[0], 2)


if __name__ == "__main__":
    unittest.main()
