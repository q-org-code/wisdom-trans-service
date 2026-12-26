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

Texts in a list are sent together, up to 10 (or 4,000 English characters) per request; an item missing or wrong in the reply is asked for again on its own.

## Engines
| Option | Model | Needs |
|---|---|---|
| (default) | Nemotron 3.5 Super on NVIDIA | the `opencode2` command with the NVIDIA provider set up; internet |
| `--local` | `ornith-1.5-9b` in LM Studio | LM Studio server on this machine; works offline, lower quality |

`WTS_NVIDIA_MODEL`, `WTS_LOCAL_MODEL` and `WTS_LOCAL_URL` change the model or server. No API key is stored or read by this program. Pinyin is made locally by `pypinyin`. Machine translations should be checked before use.

## Test
```bash
.venv/bin/python -m unittest discover -s tests
```
