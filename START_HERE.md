# Update the existing app

1. Extract this ZIP.
2. Copy its contents into your existing GitHub project, preserving the paths.
3. Replace matching files and add the new files. Keep your existing `requirements.txt` and other files.
4. Commit the update. Streamlit will rebuild the existing app.

Entry point: **`streamlit_app.py`**. Python: **3.12**. No new dependencies or secrets.

The app now opens with two animated cards:

- **PhD with me:** a short fit check for research with Dr Mehdi Khatamifar, followed by an editable email enquiry for a discussion and online interview.
- **Scholarship preparation:** the original detailed selection options are restored, one area at a time, within the newer design.

Click a card to flip and expand it. The other card moves aside, and the selected path's details and score ring appear below its header. Use the parked card to switch, or **Both paths** to return. Your answers are kept.

Your orange, yellow, green, cyan and blue palette is used throughout. Detailed explanations and progress controls are tucked into expanders.

Version 3 retains the corrected email spacing, **Number of published journal papers** field, JCU website guidance and original detailed scholarship options. The redesign changes presentation and navigation, not the scoring rules.
