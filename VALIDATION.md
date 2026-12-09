# Version 3.2 validation

Checked 9 December 2026 with Python 3.12.16, Streamlit 1.68.0 and headless Chromium 158.

**60 automated Python/DOM checks passed:**

- 47 Python checks for the card-controlled workspaces, answer retention, detailed scholarship choices, enquiry preferences, safe profile handling, email escaping and the original planning model.
- 13 JavaScript DOM checks for both cards, front/back accessibility state, opening, switching, returning home, Escape, score previews, the orange ring scale, unanswered versus answered-zero areas, completion ticks, retained dial nodes and keyboard/click navigation.

**Real-browser workflow checks also passed:**

- Two landing cards render without exposing the questionnaire first.
- A selected desktop card expanded from approximately 451 px to 856 px, while the other narrowed to approximately 134 px and moved aside.
- Selecting a research qualification updated the fit ring to 1/8.
- Selecting an academic band updated the live scholarship range.
- Both enlarged SVG dial canvases measured 480 px wide, with their centres aligned exactly to the white workspace edge: enquiry on the right, scholarship on the left.
- A blank enquiry showed eight grey segments; choosing a research master's changed the relevant segment to deep orange.
- Clicking a dial segment over the charcoal background opened the corresponding questions on both sides of the desktop layout.
- Research answers were retained after switching to scholarships and back.
- Click, Enter, Escape and Both paths controls worked.
- The 390 px phone layout opened both workspaces without horizontal overflow. The smaller dial stayed within the screen.
- The 900 px tablet layout stacked the ring and form without horizontal overflow. Both paths also passed overflow checks at 1100, 1099, 760, 500 and 320 px wide.
- Computed desktop typography was 60 px for the page heading, 18 px for the introduction, 16 px for question labels and inputs, and 14 px for supporting text and ring labels. On a 390 px phone the heading was approximately 37 px, the introduction 16 px, and the same 16/14 px form/supporting sizes were retained.
- Closed cards did not clip their text at the checked widths. The HTML centre readout stayed within the drawn ring hub.
- With the root text size enlarged to 200%, landing cards and both workspaces passed overflow checks at 1440 px and 320 px wide. The ring readout remained within its hub. This is a targeted resizing check, not a full accessibility audit.
- Reduced-motion preference disabled card transitions.
- No browser JavaScript errors or Streamlit exceptions were observed.

Desktop landing/open-workspace, phone and tablet layouts were visually inspected. The browser checks run a local test server and are reproducible with `tests/browser_checks.py`; the screenshots used for inspection are not required app assets.

No actual GitHub/Streamlit deployment or Outlook send was performed. The corrected mailto encoding and original scoring rules are retained. Software checks do not verify a candidate's claims or predict scholarship outcomes.

The release ZIP contains only files added or changed since version 3.1, preserving repository-relative paths. Scoring, candidate data, card routing and production dependencies are unchanged. Typography and the spacing needed to accommodate it have been updated; the existing card flips and raised orange ring design are retained.
