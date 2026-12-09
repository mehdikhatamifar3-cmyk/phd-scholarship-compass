# Update the existing app

This is the **version 3.9 update for your existing version 3.8 app**. It contains only the files changed or added for this update. Keep the remaining app files, including both photographs.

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

Version 3.9 improves returning to the cards and moving between pages. The outgoing paper fades, the cards fold and move together, and the incoming page appears when its content is ready. The profile's Explore my research fit button shares this transition. Keyboard focus is restored, rapid requests keep the final destination, and reduced-motion preferences are respected.

The first card-opening flip, current layout, colours, typography, campus background, dropdown improvements and candidate data remain in place. No additional image files or static-serving settings are required for this update.

The corrected email spacing, **Number of published journal papers** field, JCU website guidance and original detailed scholarship options are retained. This update changes presentation, not scoring.
