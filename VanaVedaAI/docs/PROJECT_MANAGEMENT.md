# Vana Veda AI — Project Management & Feature Map

## Product areas

| Area | User-facing purpose | Main implementation |
|---|---|---|
| Home / landing | Introduces the project and responsible-use principles | `templates/index.html` |
| Condition explorer | Searches conditions, symptoms and aliases | `/api/search`, `CONDITIONS` in `app.py` |
| Plant catalogue | Displays common/scientific names, images, topics and notes | `PLANTS`, `/api/plants` |
| Custom catalogue | Allows educational plant and condition submissions | `custom_plants`, `custom_conditions`, `/api/catalogue/add` |
| Authentication | Email/phone OTP and optional Google sign-in | `/api/auth/*`, `/auth/google*` |
| User profile | Stores display name, age, city and preferred language | `profiles`, `/api/profile` |
| Search history | Stores signed-in user's recent searches | `search_history`, `/api/history` |
| Language / speech | Translates text then uses browser speech synthesis | `/api/translate`, `speakText()` in `index.html` |
| Admin Studio | Reviews and manages custom catalogue records | `templates/admin.html`, `/api/admin/*` |
| Export | Downloads a CSV copy of plant records | `/api/admin/export.csv` |

## File ownership and change guide

- `app.py`: Backend routes, authentication, database setup, catalogue data, search matching, translation proxy, and admin APIs. Keep request validation and access checks here.
- `templates/index.html`: Public UI and front-end behavior. Keep user-facing search, cards, profile and speech controls here.
- `templates/admin.html`: Admin-only catalogue management interface. Do not expose admin APIs without the `admin_required` decorator.
- `.env`: Local secrets and service credentials. Never commit or share this file.
- `.env.example`: Safe template showing the names of configuration values without real secrets.
- `requirements.txt`: Python package dependencies.
- `run_windows.bat`: Windows setup and launch helper.
- `README.md`: Installation, integrations, operations and troubleshooting.
- `docs/PROJECT_MANAGEMENT.md`: Feature map and maintenance guide.
- `vanaveda.db`: Runtime SQLite database; back it up before replacing or moving the project.

## Admin permissions

Admin access is granted only to an authenticated email listed in `ADMIN_EMAILS`. Built-in plant profiles are read-only in Admin Studio because they are part of the source catalogue. Custom plant records and custom condition records are stored in SQLite and can be edited or removed by an admin.

## Suggested review workflow for a new plant entry

1. Confirm the botanical common name and scientific name from a reliable botanical reference.
2. Check that the image actually depicts the named species and that reuse is permitted.
3. Describe traditional associations without converting them into a treatment claim.
4. Add meaningful contraindications, interaction cautions and referral guidance.
5. Submit the entry and review it in Admin Studio.
6. Export the catalogue CSV and keep a dated backup after a release.

## Release checklist

- [ ] Start the app with `run_windows.bat` and open `http://127.0.0.1:5000`.
- [ ] Check `/health` returns `status: ok`.
- [ ] Search each recently requested topic: feverfew, leg pain, piles, sinusitis, low BP, mental depression, and bad breath.
- [ ] Check plant image loading and fallback behavior.
- [ ] Test Read Aloud in English and at least one installed Indian-language voice.
- [ ] Test sign-in and profile history.
- [ ] Test admin access with an email in `ADMIN_EMAILS` and confirm a non-admin receives 403.
- [ ] Edit and delete a test custom plant entry; export CSV.
- [ ] Back up `vanaveda.db` and `.env` securely (do not publish `.env`).

## Medical content boundary

The catalogue is an educational index. It does not diagnose, prescribe, validate a plant as a cure, or provide dosage instructions. Health-related associations need qualified clinical review before being represented as evidence-based recommendations. In particular, low blood pressure and depression should not be managed with plant suggestions in place of professional care.


## User documentation and evidence governance

- `docs/USER_GUIDE.md`: step-by-step installation and usage instructions for visitors, voice search, multilingual Read Aloud, assistant, sign-in and admins.
- `docs/BIOTECHNICAL_REVIEW_AND_VALIDATION.md`: required scientific evidence workflow, laboratory report template, status wording and safeguards against unsupported treatment claims.

Do not mark a plant entry scientifically validated based on a code test, traditional-use note, image, or an unverified statement. Require traceable source documents and qualified review appropriate to the claim.
