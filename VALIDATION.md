# Version 3.1 validation

Checked 9 December 2026 with Python 3.12.16, Streamlit 1.68.0 and headless Chromium 158.

**60 automated Python/DOM checks passed:**

- 47 Python checks for the card-controlled workspaces, answer retention, detailed scholarship choices, enquiry preferences, safe profile handling, email escaping and the original planning model.
- 13 JavaScript DOM checks for both cards, front/back accessibility state, opening, switching, returning home, Escape, score previews, the orange ring scale, unanswered versus answered-zero areas, completion ticks, retained dial nodes and keyboard/click navigation.

**Real-browser workflow checks also passed:**

- Two landing cards render without exposing the questionnaire first.
- A selected desktop card expanded from approximately 449 px to 856 px, while the other narrowed to approximately 132 px and moved aside.
- Selecting a research qualification updated the fit ring to 1/8.
- Selecting an academic band updated the live scholarship range.
- Both enlarged SVG dial canvases measured 480 px wide, with their centres aligned exactly to the white workspace edge: enquiry on the right, scholarship on the left.
- A blank enquiry showed eight grey segments; choosing a research master's changed the relevant segment to deep orange.
- Clicking a dial segment over the charcoal background opened the corresponding questions on both sides of the desktop layout.
- Research answers were retained after switching to scholarships and back.
- Click, Enter, Escape and Both paths controls worked.
- The 390 px phone layout opened both workspaces without horizontal overflow. The smaller dial stayed within the screen.
- The 900 px tablet layout stacked the ring and form without horizontal overflow. Both paths also passed overflow checks at 1100, 1099, 760, 500 and 320 px wide.
- Reduced-motion preference disabled card transitions.
- No browser JavaScript errors or Streamlit exceptions were observed.

Desktop landing/open-workspace, phone and tablet layouts were visually inspected. The browser checks run a local test server and are reproducible with `tests/browser_checks.py`; the screenshots used for inspection are not required app assets.

No actual GitHub/Streamlit deployment or Outlook send was performed. The corrected mailto encoding and original scoring rules are retained. Software checks do not verify a candidate's claims or predict scholarship outcomes.

The release ZIP contains only files added or changed since version 3.0, preserving repository-relative paths. Scoring, candidate data, card animations and production dependencies are unchanged.
