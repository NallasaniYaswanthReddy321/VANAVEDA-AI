# Software QA Report — Vana Veda AI v7 documentation update

## Checks performed for this packaged update

- Python syntax compilation: `python -m py_compile app.py` — passed.
- Inline JavaScript syntax: extracted inline scripts from `templates/index.html` and `templates/admin.html`; checked each with Node.js `node --check` — passed.
- Documentation files: verified non-empty and readable — passed.
- ZIP archive integrity: checked after packaging with Python `zipfile.testzip()` — passed.

## Checks not represented as passed

- Full end-to-end runtime/browser testing was not performed in this packaging environment.
- Microphone recognition and Read Aloud were not tested against physical microphones or all Indian-language voices.
- OTP email/SMS and Google OAuth require real provider credentials and were not verified here.
- Plant taxonomy, image identity/licensing, pharmacology, toxicology, clinical effectiveness and safety were not independently validated by a biotechnology laboratory, botanist, clinician or clinical trial.

## Correct project status

Software syntax checks passed for the listed source files. Botanical and health-related content remains educational and pending independent expert review. No blanket laboratory certification or clinical proof is claimed.


## v9 update
- Added a separate **Traditional preparation notes** display to plant result cards when a catalogue record includes that field.
- Added the user-submitted Tulsi tea note, explicitly labelled unverified and accompanied by a safety warning.
- Python and embedded JavaScript syntax checks were rerun after this change; see the release validation performed for this ZIP.
- This is a software/content display update only. It does not establish laboratory, clinical or therapeutic validation.
