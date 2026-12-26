# wisdom-trans-service

One-file command-line translation service (`wisdom_trans_service.py`): English in, ES/FR/HI/ZH-Pinyin out, JSON on stdin and stdout. See `README.md`.

- Keep it one file and keep changes small.
- Tests run offline: `.venv/bin/python -m unittest discover -s tests`.
- Never commit a virtualenv, a key or an `.env` file.
- Never read or store an API key here; OpenCode and LM Studio hold their own.
