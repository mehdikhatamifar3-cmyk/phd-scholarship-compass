# Version 3 validation

Checked 9 December 2026 with Python 3.12.16, Streamlit 1.68.0 and headless Chromium 158.

**57 automated Python/DOM checks passed:**

- 47 Python checks for the card-controlled workspaces, answer retention, detailed scholarship choices, enquiry preferences, safe profile handling, email escaping and the original planning model.
- 10 JavaScript DOM checks for both cards, front/back accessibility state, opening, switching, returning home, Escape, score previews, ring colours and ring navigation.

**Real-browser workflow checks also passed:**

- Two landing cards render without exposing the questionnaire first.
- A selected desktop card expanded from approximately 449 px to 856 px, while the other narrowed to approximately 132 px and moved aside.
- Selecting a research qualification updated the fit ring to 1/8.
- Selecting an academic band updated the live scholarship range.
- Research answers were retained after switching to scholarships and back.
- Click, Enter, Escape and Both paths controls worked.
- The 390 px phone layout opened the correct workspace without horizontal overflow.
- Reduced-motion preference disabled card transitions.
- No browser JavaScript errors or Streamlit exceptions were observed.

Desktop landing/open-workspace and phone layouts were visually inspected. The browser checks run a local test server and are reproducible with `tests/browser_checks.py`; the screenshots used for inspection are not required app assets.

No actual GitHub/Streamlit deployment or Outlook send was performed. The corrected mailto encoding and original scoring rules are retained. Software checks do not verify a candidate's claims or predict scholarship outcomes.

The release ZIP contains only files added or changed since version 2.1, preserving repository-relative paths.
