# Version 3.9 validation

Checked 10 December 2026 with Python 3.12.16, Streamlit 1.68.0 and headless Chromium 158.

**66 automated Python/DOM checks passed:**

- 49 Python checks for the three card-controlled workspaces, profile links and continuation, answer retention, detailed scholarship choices, enquiry preferences, safe profile handling, email escaping and the original planning model.
- 17 JavaScript DOM checks for all three cards, the visible supervisor identity and portrait, front/back accessibility state, opening, switching, returning home, Escape and focus restoration, score previews, the orange ring scale, unanswered versus answered-zero areas, completion ticks, retained dial nodes and keyboard/click navigation. Two new checks cover separate dial/overview views, live legend updates and navigation without duplicate visible dials.

**Real-browser workflow checks also passed:**

- The original forward opening did not invoke the added transition controller. Returning from each of the three pages and all six direct page-to-page paths completed with matched card snapshots and the appropriate paper/background. The profile's Explore my research fit action used the same transition.
- A simulated 320 ms delay before sending a navigation event held the transition until the new native content was ready; its measured readiness was approximately 553 ms in the final focused run. A rapid second navigation reached its final requested page. Every tested transition released its temporary classes and control state.
- Returning restored focus to the originating card; Escape retained that behaviour. Page switches focused the incoming heading. The 390 px touch layout navigated without horizontal overflow or JavaScript errors.
- With the browser transition API deliberately disabled, the fade fallback completed returns and switches. With reduced motion enabled, the added browser transition was not invoked. These capability checks used Chromium 158; other browser engines were not separately run.
- The full existing workflow, dropdown, typography, ring geometry, answer-retention, responsive-width and enlarged-text checks also passed. The dedicated navigation checks are reproducible with `tests/motion_checks.py`.

- The research-fit page has one large dial beside its questions and eight working area buttons in a full-width overview below. The narrow dial column no longer contains a tall legend. The initial desktop form and dial finished within approximately 8 px of one another in the composition check; the workflow suite also checked the gap before the overview. The desktop overview uses four columns, and phone layouts reflow without horizontal overflow.
- Both the dial and the overview open the relevant preparation step. Selecting Published journal papers opened Qualifications; returning to Research preparation preserved the previously selected degree. Coaching remains next to the relevant form and the contact section follows the overview.
- The landing backdrop decoded as the original 1360 × 766 WebP with static-file serving disabled. It was present on initial landing, absent from the opened workspace, and returned after All paths. The source asset is byte-identical to the supplied photograph; shading and positioning are CSS only.
- Additional visual checks at 1776 × 1092, 1366 × 768 and 390 × 844 verified the photo composition and the preparation overview. All three desktop cards fit within the checked viewport heights. The existing 18/16 px typography, orange/blue palette, perforated seams and ring-edge alignment were retained.

- A long single-choice answer scrolled all the way to its final characters on desktop hover. Leaving the row reset it to the start; a short answer stayed still. The selected answer box also scrolled on hover without changing its value.
- Keyboard navigation wrapped all single-choice answers with no clipped rows. A clipped selected answer showed its complete text in a viewport-contained preview with an `aria-describedby` association. Escape dismissed the preview, including after the native menu returned focus to the input.
- On a 390 px touch viewport and with reduced motion enabled, long single-choice answers wrapped across multiple lines and did not animate. Row and label heights were checked against their full content heights. Menus use a cream background, dark text and a blue focus highlight instead of inheriting the charcoal page background.
- A separate touch/keyboard check confirmed the full-text preview for an overflowing research-topic choice in the native virtual multi-select menu, without changing its fixed row layout.
- Choosing a long answer still updated the live scholarship ring; restoring the unanswered choice restored the original state. Repeated selections and reruns left one enhancement instance. All checks below also passed with the enhancement mounted.

- The landing page shows the slim navigation and three larger cards, without the hero, repeated research tagline, bottom card hint, progress tools or footer. The blue supervisor card displays the full name, role, affiliation and bundled portrait.
- At 1440 × 1050, the landing cards measured approximately 397 px wide and 624 px tall; all three fit above the bottom of the viewport. Their width increased from approximately 318 px in version 3.4.
- The supervisor introduction opens without a score ring or assessment inputs. Its portrait is a self-contained 320 px JPEG data URI, and its profile/publication and email links have the correct destinations. The portrait decodes on both the landing card and introduction with static-file serving disabled.
- The deployment checks run with a red host primary theme. Primary buttons still compute to the app orange, secondary buttons to the app blue; selected radios and progress fills also use orange. This verifies the colour fix independently of the host's theme configuration.
- The research-fit summary badges are absent, the card uses the new CFD airflow icon, and the profile's research themes appear as plain text.
- The profile's continuation button opens research fit. Visiting the profile between assessment cards preserves the candidate's selections.
- All three opened pages have a dotted header seam and a second seam before actions/resources. Browser checks verified full-width alignment with the white page, 18 px dark circular edge cut-outs and decorative `aria-hidden` markers at desktop, tablet, phone and enlarged-text sizes.
- A selected desktop card expanded from approximately 397 px to 856 px, while the other two narrowed to approximately 129 px and moved into a side column. The opened panel retains its previous width and ring alignment.
- Selecting a research qualification updated the fit ring to 1/8.
- Selecting an academic band updated the live scholarship range.
- Both enlarged SVG dial canvases measured 480 px wide, with their centres aligned exactly to the white workspace edge: enquiry on the right, scholarship on the left.
- A blank enquiry showed eight grey segments; choosing a research master's changed the relevant segment to deep orange.
- Clicking a dial segment over the charcoal background opened the corresponding questions on both sides of the desktop layout.
- Research answers were retained after switching to scholarships and back.
- Click, Enter, Escape and All paths controls worked.
- The 390 px phone layout opened all three workspaces without horizontal overflow. The smaller dial stayed within the screen.
- The 900 px tablet layout stacked the ring and form without horizontal overflow. The profile and both assessment paths also passed overflow checks at 1100, 1099, 760, 500 and 320 px wide.
- Computed desktop typography was approximately 35.5 px for the expanded card heading, 18 px for its introduction, question labels and inputs, and 16 px for supporting text and ring labels. On a 390 px phone the expanded heading was 30 px, while the same 18/16 px body/form/supporting sizes were retained. Dropdown option text and primary action labels were also checked at 18 px.
- Closed and parked cards did not clip their text at the checked widths. The HTML centre readout stayed within the drawn ring hub.
- With the root text size enlarged to 200%, landing cards and all three workspaces passed overflow checks at 1440 px and 320 px wide. Compact navigation buttons stacked when needed, and the ring readout remained within its hub. This is a targeted resizing check, not a full accessibility audit.
- Reduced-motion preference disabled card transitions.
- No browser JavaScript errors or Streamlit exceptions were observed.

Desktop landing/open-workspace, phone and tablet layouts were visually inspected. The browser checks run a local test server and are reproducible with `tests/browser_checks.py`; the screenshots used for inspection are not required app assets.

No actual GitHub/Streamlit deployment or Outlook send was performed. The corrected mailto encoding and original scoring rules are retained. Software checks do not verify a candidate's claims or predict scholarship outcomes.

The release ZIP contains only files changed or added since version 3.8 and is intended for that existing app. Source hashes confirm that version 3.9 does not change the scoring model, candidate data, email encoding, dropdown enhancement, ring assets, photographs or production dependencies. Static colours, typography, layout and perforations are retained. The deck's DOM setting and motion coordination are updated. No new image files, dependencies or static-file setup are required. Replaying this update over version 3.8 reproduces every current source file.
