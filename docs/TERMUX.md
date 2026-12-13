# Termux setup

This project can be developed on Android with Termux. Running large models locally may be too resource-intensive on a phone; a separate PC or hosted model endpoint can be used.

```bash
pkg update
pkg install python git
git clone https://github.com/tasib945537-ux/Link-ai.git
cd Link-ai
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
uvicorn backend.app:app --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000 in the phone browser.

Only run commands you understand and trust. The app does not need root access. Do not expose this unauthenticated development server to the public internet.
