#!/usr/bin/env python3
"""Wisdom Translation Service: English to Spanish, French, Hindi, Chinese Pinyin.

Usage: python3 wisdom_trans_service.py < input.json > output.json

Input is one object, or a list of them:
    {"type": "THOUGHT", "title": "...", "content": "..."}
type is TOPIC, THOUGHT, QUOTE or PASSAGE; give title, content or both.
Other keys (such as "name") are passed through. Each result adds es_, fr_,
hi_ and zh_ title and content. A failed item gets "error" and no
translations. Exit status: 0 all translated, 1 some failed, 2 bad input.

The English text is sent to Google's public translate endpoint.
"""

from __future__ import annotations

import json
import re
import sys
import time

TYPES = ("TOPIC", "THOUGHT", "QUOTE", "PASSAGE")
LANGUAGES = (("es", "es"), ("fr", "fr"), ("hi", "hi"), ("zh", "zh-CN"))
FULL_WIDTH = str.maketrans({
    "：": ":", "；": ";", "，": ",", "。": ".", "！": "!", "？": "?",
    "「": '"', "」": '"', "『": "'", "』": "'", "【": "[", "】": "]",
    "《": "<", "》": ">", "—": "-", "…": "...",
})
GOOGLE_LIMIT = 5000  # characters per request
MIN_INTERVAL = 0.3  # seconds between requests (Google allows 5 a second)
_last_request = 0.0


def google(text: str, code: str) -> str:
    """One paced request to Google."""
    global _last_request
    from deep_translator import GoogleTranslator

    time.sleep(max(0.0, _last_request + MIN_INTERVAL - time.monotonic()))
    _last_request = time.monotonic()
    out = GoogleTranslator(source="en", target=code).translate(text)
    if not out:
        raise ValueError(f"empty translation for {code}")
    return out


def pinyin(text: str) -> str:
    from pypinyin import Style, lazy_pinyin

    syllables = lazy_pinyin(text, style=Style.TONE)
    return " ".join(s.strip() for s in syllables).translate(FULL_WIDTH)


def translate_text(text: str, code: str) -> str:
    """Translate English text; zh-CN comes back as Pinyin."""
    # Paragraph by paragraph for Pinyin (keeps blank lines) and long texts.
    split = code == "zh-CN" or len(text) >= GOOGLE_LIMIT
    parts = re.split(r"\n{2,}", text) if split else [text]
    out = [google(p, code) for p in parts]
    if code == "zh-CN":
        out = [pinyin(p) for p in out]
    return re.sub(r"[^\S\n]{2,}", " ", "\n\n".join(out)).strip()


def single_quotes(text: str) -> str:
    """Quotes nested inside a property value are single quotes."""
    return re.sub('["\u201c\u201d\u201e]', "'", text)


def translate_item(item: dict) -> dict:
    if str(item.get("type", "")).upper() not in TYPES:
        raise ValueError(f"type must be one of {', '.join(TYPES)}")
    fields = {k: str(item.get(k) or "").strip() for k in ("title", "content")}
    if not any(fields.values()):
        raise ValueError("give title, content or both")
    return {
        f"{lang}_{field}": single_quotes(translate_text(text, code))
        for lang, code in LANGUAGES
        for field, text in fields.items()
        if text
    }


def main() -> int:
    if sys.argv[1:]:
        print(__doc__)
        return 0 if sys.argv[1] in ("-h", "--help") else 2
    try:
        data = json.load(sys.stdin)
        items = data if isinstance(data, list) else [data]
        if not all(isinstance(i, dict) for i in items):
            raise ValueError("expected an object or a list of objects")
    except ValueError as exc:
        print(json.dumps({"error": f"bad input: {exc}"}))
        return 2
    results, failed = [], False
    for item in items:
        try:
            results.append({**item, **translate_item(item)})
        except Exception as exc:  # noqa: BLE001
            results.append({**item, "error": f"{type(exc).__name__}: {exc}"})
            failed = True
    print(json.dumps(results if isinstance(data, list) else results[0],
                     ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
