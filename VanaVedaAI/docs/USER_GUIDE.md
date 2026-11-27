# Vana Veda AI — User, Admin and Setup Guide

This guide explains how to install and use the supplied Vana Veda AI v7 project on Windows. The application is an educational botanical knowledge explorer, not a diagnosis, treatment or prescribing service.

## 1. Before you start

- Windows 10 or 11.
- Python 3.10 or newer installed and available through the `py` launcher.
- Current Google Chrome or Microsoft Edge recommended.
- Internet access for remote plant images, translation, and optional authentication providers.
- Extract the ZIP completely. Do not run the application from the compressed ZIP preview, OneDrive sync conflict copy, or a read-only location.

## 2. First-time installation

1. Download and extract the project ZIP.
2. Open the extracted `VanaVedaAI` folder. You should see `app.py`, `requirements.txt`, `.env.example`, `run_windows.bat`, and `templates`.
3. Double-click `run_windows.bat`.
4. On first run, the script creates a `venv` virtual environment, installs the packages in `requirements.txt`, copies `.env.example` to `.env` if needed, and starts Flask.
5. Keep the black terminal window open while using the site.
6. Open Chrome or Edge and enter `http://127.0.0.1:5000` in the address bar.
7. To stop the server, return to the terminal and press `Ctrl+C`.

### Manual setup if the batch file does not run

Open Command Prompt in the `VanaVedaAI` folder and run these commands one at a time:

```bat
py -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
copy .env.example .env
python -m flask --app app run --host 127.0.0.1 --port 5000
```

Then open `http://127.0.0.1:5000`.

## 3. Explore the public website

1. Open the homepage.
2. Use the language selector in the top navigation to choose an available language.
3. In the search area, enter a condition/topic, common plant name, or scientific name.
4. Select a search mode if you want to narrow the search: All fields, Condition/symptom, Plant name, or Scientific name.
5. Press **Search**. Read the returned plant cards, traditional-knowledge descriptions and safety notes.
6. Press **All plants** to browse the catalogue.
7. Press **＋ Add** to submit an educational plant or condition entry if that feature is enabled for the current session.

Search results are educational associations in the catalogue. They are not proof that a plant treats the searched condition.

## 4. Use microphone search (speak instead of typing)

1. Open the site in a current version of Chrome or Edge.
2. Select the language you intend to speak before starting.
3. Press the **🎙 Speak** button next to the search field.
4. If the browser asks, choose **Allow** for microphone access.
5. Wait for the microphone status message and speak a short phrase, for example, a plant name or a search topic.
6. The browser speech-recognition service converts your speech to text; the recognized words are placed into the search field and the app runs the search.
7. If recognition fails, press Speak again or type the query manually.

### Microphone troubleshooting

- Check the browser's site-permission icon near the address bar and set Microphone to Allow.
- Confirm Windows Settings → Privacy & security → Microphone permits desktop apps/browser access.
- Close other apps that may be using the microphone; check the selected Windows input device.
- Use Chrome or Edge and test on `localhost` (`127.0.0.1`). Browser speech recognition is not available in every browser or language.
- A language appearing in the selector does not guarantee speech recognition support for that language on the current device/browser.
- If the mic control reports that speech recognition is unsupported, use typed search. The app does not record or store raw audio as part of this browser recognition flow.

## 5. Ask the Botanical Knowledge Assistant

1. Find the **Botanical Knowledge Assistant** panel on the dashboard.
2. Type a question about a plant or a safety note into its question field.
3. Press **Ask assistant**.
4. Read the answer and any linked plant names. The response is generated from catalogue matches and saved educational text.

The current v7 assistant is catalogue-grounded retrieval, not a connected GPT/Gemini/Claude model. It may not understand questions outside its stored catalogue. If there is no matching record, it should not invent a plant recommendation.

## 6. Change language and use Read Aloud

1. Choose a language from the top language selector.
2. Use the page's Read dashboard or Read results aloud control.
3. The application attempts to translate the text using its translation endpoint, then asks the browser's speech synthesis engine to speak it.
4. If the selected voice is unavailable, the browser may use a fallback voice or may not speak in the expected language.

To install additional Windows voices, open Windows Settings → Time & language → Speech / Language options and install the desired speech feature if offered. Restart the browser after installing voices. Translation and speech depend on network, browser and device support; check important translations with a fluent human reviewer.

## 7. Sign in and use your profile

- Choose Email or Phone in the sign-in dialog and request a one-time verification code.
- Enter the code and verify.
- For local development without SMTP/SMS credentials, the development OTP may be printed in the Flask terminal. Do not use this development behavior for a public production deployment.
- Open the profile area to update the display name, optional profile fields and preferred language, and to view signed-in search history.
- Google sign-in appears only when the OAuth configuration is set up.

## 8. Configure the Admin Studio

1. Stop Flask with `Ctrl+C`.
2. Open `.env` in Notepad.
3. Set `ADMIN_EMAILS` to the exact email address you will use to sign in. Multiple addresses may be comma-separated.
4. Replace `FLASK_SECRET_KEY` with a long, random secret value.
5. Save `.env` and restart `run_windows.bat`.
6. Sign in using the matching email address.
7. Open **Admin** in the navigation or go to `http://127.0.0.1:5000/admin`.

Admins can view overview/analytics, inspect built-in and custom plant entries, edit or delete custom plant records, delete custom condition records, filter the catalogue and export plant data as CSV. Built-in records are read-only in the dashboard and are maintained in `PLANTS` inside `app.py`.

## 9. Optional provider configuration

- Email OTP: configure SMTP host, port, username, password and sender in `.env`.
- SMS OTP: configure Twilio account SID, auth token and sender number.
- Google sign-in: configure OAuth client ID, client secret and callback URL.
- Translation: the current app uses a remote translation endpoint. Review provider terms, privacy and reliability before public deployment.

Never publish `.env`, API keys, SMTP passwords, OAuth secrets or Twilio tokens. Keep `.env` out of Git and out of shared ZIPs.

## 10. Back up and maintain the project

- Stop the app before copying the SQLite database for a consistent backup.
- Back up `vanaveda.db` if it exists, plus your `.env` stored securely and separately.
- Keep a copy of the original ZIP before upgrading source files.
- Use Admin CSV export as a portable catalogue snapshot, but remember it is not a full database backup.
- Test changes on a copy of the database before applying them to the main project.

## 11. Common problems

| Problem | What to check |
|---|---|
| Page not found / connection refused | Confirm the terminal says Flask is running; use `http://127.0.0.1:5000`; do not open the ZIP URL. |
| `py` is not recognized | Install Python from the official Python distribution and enable the launcher / PATH, or use `python` if available. |
| Dependency installation fails | Check internet access and Python version; run `python -m pip install -r requirements.txt` in the project folder. |
| Port 5000 is busy | Stop the other server or change the port in the Flask command and use the matching local URL. |
| Admin page returns 403 | Sign in with the exact email in `ADMIN_EMAILS`; restart after editing `.env`. |
| OTP does not arrive | Check SMTP/Twilio credentials and provider logs; in local development check the Flask terminal. |
| Plant image is missing | Check internet access and image host availability; use a licensed replacement image URL. |
| Microphone does not start | Allow browser and Windows microphone access; try Chrome/Edge; check input device and selected speech language. |
| Read Aloud speaks wrong language | Confirm translation succeeded and a matching Windows/browser voice is installed. |
| Assistant says no match | The current assistant only retrieves from the catalogue; add a properly reviewed record or use a qualified professional. |

## 12. Safety and responsible use

Do not use this application to diagnose symptoms, select a treatment, change prescribed medicine or calculate a plant dosage. Do not rely on plant suggestions for low blood pressure, depression, fever or other potentially serious conditions. Seek a qualified healthcare professional for medical concerns. The project is an educational software prototype and its plant entries require expert review before publication as health information.
