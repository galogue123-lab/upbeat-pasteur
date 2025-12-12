# Terminal Onboarding Checklist

1. Create virtual environment

```bash
python -m venv .venv
```

2. Activate

- Windows (PowerShell/CMD):

```powershell
.venv\Scripts\activate
```

- Linux/macOS:

```bash
source .venv/bin/activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
# or with uv wrapper if you use it
uv pip install -r requirements.txt
```

4. Create database (Postgres)

```bash
psql -U postgres -c "CREATE DATABASE emberbuild_backoffice;"
```

5. Run development server

```bash
uvicorn app.main:app --reload
```

Notes:
- Trust the workspace in VS Code (green "Trust" prompt) to allow AI/extensions to perform multi-file edits and create files/folders.
- The workspace includes settings to reduce file watcher noise and increase memory for large files.
- If an AI extension needs terminal access, confirm its prompts when enabling.
