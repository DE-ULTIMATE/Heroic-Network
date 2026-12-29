# HEROIC NETWORK

**Discover · Connect · Trade**

Heroic Network is a Flask-powered marketplace for buyers and independent sellers.

## Source package

Download **Heroic-Network-Project.zip** from the repository and extract it. The archive contains the complete Flask project, templates, responsive styling, JavaScript, dependencies and PythonAnywhere deployment guide.

The application source is inside the extracted `heroic-network/` directory.

## Included features

- Buyer and seller registration with secure password hashing
- Searchable marketplace, category filters, sorting and pagination
- Seller dashboard and listing management
- Image uploads with validation (JPG, PNG and WebP; 5 MB maximum)
- Private buyer-to-seller enquiries and replies
- Admin listing moderation
- CSRF protection and security headers
- SQLite database and PythonAnywhere WSGI entry point

## Run locally

```bash
cd heroic-network
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Deploy

Follow `heroic-network/README.md` inside the source archive for the full PythonAnywhere setup.

**Production checklist:** configure a unique `SECRET_KEY`, HTTPS and database backups before launch. This first release is enquiry-based; payment processing, seller verification and delivery workflows are not included.
