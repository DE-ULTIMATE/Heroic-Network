# Open Heroic Network in VS Code

## What you need

- Python 3.11 or newer
- Visual Studio Code
- The Microsoft Python extension in VS Code

## Quick start on Windows

1. Extract the ZIP file to a normal folder, for example `Documents\Heroic-Network`.
2. Open VS Code.
3. Choose **File → Open Folder** and select the extracted `Heroic-Network` folder.
4. Open the VS Code terminal: **Terminal → New Terminal**.
5. Run:

   ```powershell
   .\setup_windows.bat
   ```

   The setup script creates a local virtual environment, installs the packages, creates your local `.env` from `.env.example`, and starts the site.

6. Open **http://127.0.0.1:5000** in your browser.

The first installation needs an internet connection to download Python packages.

## Manual setup (Windows, macOS or Linux)

Open the VS Code terminal in the project folder:

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install requirements:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, then run:

```bash
python app.py
```

## Previewing the site

- Home: `http://127.0.0.1:5000/`
- Marketplace: `http://127.0.0.1:5000/marketplace`
- Health check: `http://127.0.0.1:5000/health`

The SQLite database is created automatically at `instance/heroic_network.db`.

## Creating your first admin account locally

1. Open `.env`.
2. Set `HEROIC_ADMIN_EMAIL` to the email address you intend to use for your admin account.
3. Restart the app if it is already running.
4. Register using that exact email address. It will be assigned the admin role.
5. Keep your admin login private. Do not share your local `.env` file.

To change the admin email later, change the environment variable before registering the new account. Existing account roles are not changed automatically.

## Test the project

With the virtual environment active:

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
Heroic-Network/
├── app.py
├── wsgi.py
├── requirements.txt
├── .env.example
├── README.md
├── README_VSCODE.md
├── setup_windows.bat
├── instance/
├── static/
│   ├── style.css
│   └── uploads/
├── templates/
│   └── main.html
├── tests/
│   └── test_smoke.py
└── .vscode/
    ├── launch.json
    ├── settings.json
    └── tasks.json
```

## Important before public deployment

This is an MVP preview. It currently supports accounts, listings, seller editing/deletion, listing photos, enquiries and admin moderation. It does not yet process payments or provide order fulfilment, seller identity verification, password reset or a full dispute workflow.

Use fictional test data while reviewing. Replace the development secret with a strong private production secret, use HTTPS, configure database backups and complete a security review before opening it to the public.
