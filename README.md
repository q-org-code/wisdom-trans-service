# wisdom-trans-service

A small command-line translation service: give it the English title and/or text of a TOPIC, THOUGHT, QUOTE or PASSAGE and it returns Spanish, French, Hindi and Chinese (Pinyin) translations as JSON. It grew out of the [Wisdom Translator](https://github.com/q-org-code/wisdom-trans) desktop app.

## Install
```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Use
```bash
echo '{"type": "THOUGHT", "title": "Hope", "content": "Hope equals desire plus expectation."}' \
  | .venv/bin/python wisdom_trans_service.py
```
Input is one object or a list. The result repeats the input and adds `es_title`, `es_content`, `fr_title`, `fr_content`, `hi_title`, `hi_content`, `zh_title` and `zh_content`. Quotation marks inside a translation are returned as single quotes. A failed item gets an `error` key and no translations. Exit status: `0` all translated, `1` some failed, `2` bad input.

The text is sent to Google's public translate endpoint, which limits how often it can be called and may block a busy network for a while. Machine translations should be checked before use.

## Test
```bash
.venv/bin/python -m unittest discover -s tests
```
