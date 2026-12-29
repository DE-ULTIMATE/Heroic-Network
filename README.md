# HEROIC NETWORK
**Discover · Connect · Trade**

Heroic Network is a Flask-powered marketplace for buyers and independent sellers.

## Current MVP features
- Buyer and seller registration with secure password hashing
- Searchable marketplace with category filters
- Seller dashboard, listing creation, editing and deletion
- Optional JPG, PNG and WebP listing photos (5 MB maximum)
- Private buyer-to-seller enquiries and replies
- Admin moderation queue for new listings
- SQLite storage, CSRF protection and basic security headers
- Responsive landing page and mobile-friendly layouts

This is an enquiry-first marketplace. It does not process payments or provide delivery, seller identity verification or dispute handling yet.

## Run locally
Use the Python version currently offered for your account in PythonAnywhere's Web tab (Python 3.13 is shown in the current setup guide).

```bash
python -m venv .venv
# Activate your environment, then:
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

The SQLite database is created in `instance/heroic_network.db` when the app starts.

## First admin account
Set `HEROIC_ADMIN_EMAIL` to the administrator's email **before that person registers**. An account registering with that exact email receives the admin role. Keep this setting private.

## Deploy to PythonAnywhere
1. Open a Bash console on PythonAnywhere.
2. Clone this repository:
   ```bash
   git clone https://github.com/DE-ULTIMATE/Heroic-Network.git
   cd Heroic-Network
   mkvirtualenv --python=/usr/bin/python3.13 heroic-network
   pip install -r requirements.txt
   ```
3. In the **Web** tab, create a Flask web app using the virtualenv above.
4. In the WSGI configuration file, use this (replace the account path and secret):
   ```python
   import os, sys
   project_home = '/home/YOUR_USERNAME/Heroic-Network'
   if project_home not in sys.path:
       sys.path.insert(0, project_home)
   os.environ['SECRET_KEY'] = 'USE-A-LONG-RANDOM-SECRET'
   os.environ['COOKIE_SECURE'] = 'true'
   # Optional: set before the chosen admin registers:
   # os.environ['HEROIC_ADMIN_EMAIL'] = 'admin@example.com'
   from app import app as application
   ```
5. Ensure the `instance/` directory is writable by your account, then reload the web app.
6. Check `https://YOUR-DOMAIN/health`.

For later updates, run `git pull` from the repository directory and reload the web app. Back up the SQLite database before making schema changes.

## Production checklist
- Use a unique secret key and HTTPS.
- Back up the database.
- Test with separate buyer, seller and admin accounts and fictional listings.
- Add monitoring, rate limiting, password reset, seller verification, Terms and Privacy information before inviting the public.
- Connect a payment provider only after deciding the marketplace's payment and refund policies. Never store raw card details.

Built by DE-ULTIMATE. **Think. Code. Create. Innovate.**
