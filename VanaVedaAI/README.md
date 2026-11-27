# Vana Veda AI — Complete Project Package

A Flask + SQLite educational botanical knowledge explorer. The app helps visitors search health topics and view plant profiles, botanical names, traditional-use context, images, and safety notes. It is **not** a diagnostic or treatment system. Traditional associations do not establish clinical effectiveness.

## 1. Features

### Public website
- Responsive, polished green botanical interface for desktop and mobile.
- Search by condition or symptom; quick-search topic chips; browse the plant catalogue.
- Microphone search: tap **Speak** and say a symptom or plant name instead of typing (Chrome/Edge speech recognition; microphone permission required).
- Catalogue-grounded Botanical Knowledge Assistant: asks plain-language questions and answers only from saved plant profiles; it does not invent treatments or provide diagnosis.
- Admin usage analytics: daily search activity, popular topics, total searches, and 30-day active searchers (based on signed-in searches).
- Plant profile cards with common name, scientific name, image, associated topics, traditional knowledge note, and safety note.
- Indian language selector and translated Read Aloud support for supported languages. Speech voice availability depends on the browser and installed Windows language voices.
- Email OTP and phone OTP sign-in integrations (provider settings required for actual delivery).
- Optional Google sign-in (OAuth credentials required).
- User profile, preferred language, and personal search history.
- Add educational plant and condition entries.

### Admin Studio
- Private `/admin` dashboard.
- Overview metrics: users, searches, built-in and custom catalogue counts.
- Browse built-in plant records (read-only) and custom plant records.
- Edit/delete custom plant records and delete custom condition records.
- Search/filter catalogue entries.
- Export the full plant catalogue as CSV.
- Admin access is controlled by `ADMIN_EMAILS` in `.env`; users must first sign in with the matching email.

### Database
SQLite creates `vanaveda.db` automatically on first run. Existing databases are retained. Tables include users, OTP codes, profiles, search history, custom conditions, and custom plant profiles.

## 2. Project structure

```text
VanaVedaAI/
├── app.py                  # Flask routes, authentication, SQLite, search and admin APIs
├── requirements.txt        # Python dependencies
├── run_windows.bat         # Windows one-click startup
├── .env.example            # Environment configuration template
├── README.md               # Setup and usage guide
├── vanaveda.db             # Created automatically at runtime
└── templates/
    ├── index.html          # Public website and browser-side interactions
    └── admin.html          # Admin Studio UI
```

## 3. Requirements
- Windows 10/11 (or another OS with Python 3.10+).
- Python 3.10 or newer.
- Internet connection for remote botanical image URLs, translation service, and configured OTP/OAuth providers.
- Chrome or Edge recommended for browser speech synthesis.

## 4. Run on Windows
1. Extract the ZIP file to a normal folder (do not run it from inside the ZIP preview).
2. Open the `VanaVedaAI` folder.
3. Double-click `run_windows.bat`.
4. Wait for the terminal to show the Flask server address.
5. Open `http://127.0.0.1:5000` in Chrome or Edge.
6. Keep the terminal open while using the website.

The first run creates a virtual environment, installs dependencies, and creates `.env` from `.env.example`.

## 5. Enable the Admin Studio
1. Open `.env` in Notepad.
2. Change `ADMIN_EMAILS=your-admin-email@example.com` to the exact email address you will use to sign in. Multiple addresses can be comma-separated.
3. Set `FLASK_SECRET_KEY` to a long random secret string.
4. Save the file and restart the server.
5. Sign in to the public website with that email using OTP.
6. Click **Admin** in the top navigation or open `http://127.0.0.1:5000/admin`.

Example configuration (replace the sample values):

```env
FLASK_SECRET_KEY=put-a-long-random-secret-here
ADMIN_EMAILS=admin@example.com
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your-smtp-user
SMTP_PASSWORD=your-smtp-password
SMTP_FROM=Vana Veda AI <noreply@example.com>
```

Do not share `.env` or publish provider passwords. In local development, if email/SMS credentials are not configured, OTP is printed in the Flask terminal.

## 6. Optional integrations

### Email OTP
Configure `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, and `SMTP_FROM`. Your email provider may require an app password.

### SMS OTP
Configure `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, and `TWILIO_FROM_NUMBER`. Phone numbers must include a country code, for example `+91...`.

### Google sign-in
Install the included Authlib dependency and configure `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, and `GOOGLE_REDIRECT_URI` in `.env`. Add the callback URL to your Google OAuth client settings.

### Read Aloud and translation
The app translates the text before speech when the translation endpoint responds successfully. The browser then uses a matching installed voice when available. If a selected language voice is missing, install that language's speech voice in Windows Settings → Time & language → Speech, then restart the browser. Some less-common Indian languages may not have a device voice.

## 7. Voice search
- Open the site on `http://127.0.0.1:5000` in current Chrome or Edge.
- Allow microphone access when prompted.
- Choose the language first, tap **Speak**, and say the symptom or plant name.
- Speech recognition is browser/device dependent; if unavailable or denied, typing remains available.

## 8. Botanical assistant and evidence status
- The assistant retrieves matching entries from the local catalogue and quotes their educational notes and safety notes. It is a grounded search assistant, not a generative medical AI model.
- Built-in records contain educational wording, but this package does not claim independent clinical review or clinical validation. Admins should verify botanical identity, source references, image licensing, and safety wording with qualified domain experts before publishing.
- Traditional-use associations must never be presented as proof of efficacy.

## 9. Adding and managing catalogue records
- From the public website, use **＋ Add** to add an educational condition or plant profile.
- Admins can review custom entries in Admin Studio.
- Built-in profiles are maintained in the `PLANTS` list in `app.py` and are read-only from the dashboard.
- Custom entries are stored in SQLite. Back up `vanaveda.db` before moving or replacing the project.
- Use **Export catalogue CSV** in Admin Studio for a portable plant catalogue export.

## 8. Important project limitations
- The condition list is a broad starter index, not every disease worldwide.
- Plant-topic links are educational/traditional associations, not clinically validated treatment mappings.
- No plant, recipe, or dosage should be presented as a cure. The app intentionally avoids dosing instructions.
- Remote images can fail if their host changes the file path or blocks hotlinking. Replace an image URL in a custom profile if necessary.
- Translation and speech quality vary by language, network, browser, and installed voice.
- For a public production deployment, add HTTPS, CSRF protection, rate limiting, secure secret management, backups, audit logging, and a clinician-reviewed evidence workflow before launch.

## 9. Troubleshooting
- **Page not opening:** extract the ZIP fully, run `run_windows.bat`, and open `http://127.0.0.1:5000` (not the ZIP file URL).
- **Port already in use:** close the previous Flask terminal or set another `PORT` in `.env`.
- **OTP not arriving:** check provider settings; during local development, check the Flask terminal for `[DEV OTP]`.
- **Admin page says 403:** check that the signed-in email exactly matches `ADMIN_EMAILS`, then restart Flask.
- **Images missing:** check the internet connection and replace the image URL if the source no longer hosts the image.
- **Read Aloud uses English:** check whether translation succeeded and install the selected language speech voice in Windows.

---
Vana Veda AI · Educational botanical knowledge explorer · Not a substitute for professional medical care.

## 10. Detailed project management map
See `docs/PROJECT_MANAGEMENT.md` for the feature-to-file map, admin permissions, plant-entry review workflow, and release checklist.

## 11. Step-by-step usage manual
See `docs/USER_GUIDE.md` for Windows installation, public website usage, microphone search, Botanical Knowledge Assistant, language selection, Read Aloud, sign-in, Admin Studio, backups and troubleshooting.

## 12. Botanical / biotechnical evidence status
See `docs/BIOTECHNICAL_REVIEW_AND_VALIDATION.md` for the distinction between software syntax checks, botanical identification, laboratory assays and clinical evidence. **This package does not claim that all plant-condition associations are scientifically proven or certified by biotechnology laboratories.** No signed lab or clinical validation reports were supplied. Records must remain educational and pending independent review until genuine evidence is documented.

## 7. Run with Docker (one command)

Docker Desktop must be installed and running. From the folder containing `docker-compose.yml`, run:

```bash
docker compose up --build
```

Then open **http://localhost:5000**. This port serves the Vana Veda AI Flask application (not a default web-server page).

To stop the app, press `Ctrl+C`. To stop and remove the container, run:

```bash
docker compose down
```

The SQLite database is stored in the named Docker volume `vanaveda_data`, so it remains available when the container is recreated. The application starts without SMTP, Twilio, or Google OAuth credentials; those optional sign-in integrations need their respective credentials to deliver OTPs or enable Google sign-in. For a real public deployment, set a strong `FLASK_SECRET_KEY` and configure only the provider credentials you use. Do not commit `.env`.

Optional: copy `.env.example` to `.env` and set the values before running Compose. No `.env` file is required for the basic app to start.
