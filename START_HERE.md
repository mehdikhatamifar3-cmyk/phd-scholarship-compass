# Update the existing app

1. Extract this ZIP.
2. Copy its contents into your existing GitHub project, preserving the paths.
3. Replace matching files and add the new files. Keep your existing `requirements.txt` and other files.
4. Commit the update. Streamlit will rebuild the existing app.

Entry point: **`streamlit_app.py`**. Python: **3.12**. No new dependencies or secrets.

The app opens with three animated cards:

- **Meet Dr Khatamifar:** a personal introduction, research profile and contact links.
- **PhD with me:** a short fit check for research with Dr Mehdi Khatamifar, followed by an editable email enquiry for a discussion and online interview.
- **Scholarship preparation:** the original detailed selection options are restored, one area at a time, within the newer design.

Click a card to flip and expand it. The other cards move aside, and the selected path's details appear below its header. The two assessment paths include a score ring. Use a parked card to switch, or **All paths** to return. Your answers are kept.

Your orange, yellow, green, cyan and blue palette is used throughout. Detailed explanations and progress controls are tucked into expanders.

Version 3.8 balances the opened research-fit page: the questions and ring share the top row, with all eight preparation areas in a full-width overview below. Your supplied JCU photo adds a softly shaded backdrop to the landing page. It is hidden on the opened pages.

The package includes the recent dropdown hover scrolling, larger cards, shared readable typography, perforated pages, embedded portrait and button-colour fixes. When copying this cumulative update over versions 3.3–3.7, include **`static/jcu_campus.webp`**, **`compass/dropdown.js`** and **`compass/portrait_data.py`**. Both photographs work without a static-serving setting.

The corrected email spacing, **Number of published journal papers** field, JCU website guidance and original detailed scholarship options are retained. This update changes presentation, not scoring.
