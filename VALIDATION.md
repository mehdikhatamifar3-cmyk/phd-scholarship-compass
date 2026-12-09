# Version 3.4 validation

Checked 9 December 2026 with Python 3.12.16, Streamlit 1.68.0 and headless Chromium 158.

**64 automated Python/DOM checks passed:**

- 49 Python checks for the three card-controlled workspaces, profile links and continuation, answer retention, detailed scholarship choices, enquiry preferences, safe profile handling, email escaping and the original planning model.
- 15 JavaScript DOM checks for all three cards, the visible supervisor identity and portrait, front/back accessibility state, opening, switching, returning home, Escape and focus restoration, score previews, the orange ring scale, unanswered versus answered-zero areas, completion ticks, retained dial nodes and keyboard/click navigation.

**Real-browser workflow checks also passed:**

- Three landing cards render without exposing a questionnaire first. The blue supervisor card displays the full name, role, affiliation and bundled portrait.
- The supervisor introduction opens without a score ring or assessment inputs. Its portrait is a self-contained 320 px JPEG data URI, and its profile/publication and email links have the correct destinations. The portrait decodes on both the landing card and introduction with static-file serving disabled.
- The deployment checks run with a red host primary theme. Primary buttons still compute to the app orange, secondary buttons to the app blue; selected radios and progress fills also use orange. This verifies the colour fix independently of the host's theme configuration.
- The research-fit summary badges are absent, the card uses the new CFD airflow icon, and the profile's research themes appear as plain text.
- The profile's continuation button opens research fit. Visiting the profile between assessment cards preserves the candidate's selections.
- A selected desktop card expanded from approximately 318 px to 856 px, while the other two narrowed to approximately 129 px and moved into a side column.
- Selecting a research qualification updated the fit ring to 1/8.
- Selecting an academic band updated the live scholarship range.
- Both enlarged SVG dial canvases measured 480 px wide, with their centres aligned exactly to the white workspace edge: enquiry on the right, scholarship on the left.
- A blank enquiry showed eight grey segments; choosing a research master's changed the relevant segment to deep orange.
- Clicking a dial segment over the charcoal background opened the corresponding questions on both sides of the desktop layout.
- Research answers were retained after switching to scholarships and back.
- Click, Enter, Escape and All paths controls worked.
- The 390 px phone layout opened all three workspaces without horizontal overflow. The smaller dial stayed within the screen.
- The 900 px tablet layout stacked the ring and form without horizontal overflow. The profile and both assessment paths also passed overflow checks at 1100, 1099, 760, 500 and 320 px wide.
- Computed desktop typography was 60 px for the page heading, 18 px for the introduction, 16 px for question labels and inputs, and 14 px for supporting text and ring labels. On a 390 px phone the heading was approximately 37 px, the introduction 16 px, and the same 16/14 px form/supporting sizes were retained.
- Closed and parked cards did not clip their text at the checked widths. The HTML centre readout stayed within the drawn ring hub.
- With the root text size enlarged to 200%, landing cards and all three workspaces passed overflow checks at 1440 px and 320 px wide. Compact navigation buttons stacked when needed, and the ring readout remained within its hub. This is a targeted resizing check, not a full accessibility audit.
- Reduced-motion preference disabled card transitions.
- No browser JavaScript errors or Streamlit exceptions were observed.

Desktop landing/open-workspace, phone and tablet layouts were visually inspected. The browser checks run a local test server and are reproducible with `tests/browser_checks.py`; the screenshots used for inspection are not required app assets.

No actual GitHub/Streamlit deployment or Outlook send was performed. The corrected mailto encoding and original scoring rules are retained. Software checks do not verify a candidate's claims or predict scholarship outcomes.

The release ZIP contains only files added or changed since version 3.3, preserving repository-relative paths. The palette values, typography tokens, score-ring assets, scoring, candidate data and production dependencies are unchanged. Portrait loading, native control colours, the PhD icon and passive summary labels are updated. Include the new `compass/portrait_data.py` module when deploying; no static-file setup is required for the photo.
