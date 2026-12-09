# PhD with Dr Mehdi Khatamifar

A personal Streamlit app for candidates considering a PhD with [Dr Mehdi Khatamifar at JCU](https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2), presented as three animated ticket-style cards.

## Install this update

This version 3.9 ZIP contains **only files changed or added since version 3.8**. Install it over your current version 3.8 app, preserving the `compass/` and `tests/` paths. Replace matching files and add the new ones. Keep the existing photographs, other app files and `requirements.txt`; no new image upload or dependency is needed. Deploy or rerun the updated app, then refresh the page.

Commit the changed files to GitHub. Streamlit Community Cloud will pick up the repository update. The entry point remains **`streamlit_app.py`** and the tested runtime is **Python 3.12 / Streamlit 1.68.0**. No new Python dependencies, secrets or API keys are required.

## Three cards

Choose **Meet Dr Khatamifar**, **PhD with me** or **Scholarship preparation**. The selected card flips and expands; the other two park in a compact side column. On phones they become two navigation buttons above the open card, stacking on very narrow screens or with enlarged text. Click a parked card to switch, or **All paths** to return. Answers are retained between all three choices.

Returning to the cards now folds the open header back into its card while the other cards move into place. Switching pages coordinates the card movement, outgoing paper, incoming content and background. The transition waits briefly for Streamlit to replace the native workspace, which avoids showing the new header over the previous page. The first opening keeps its existing flip. The profile's Explore my research fit button uses the same coordinated navigation.

Focus returns to the originating card on return, and moves to the new page heading after a switch. A rapid second request keeps its final destination. Reduced-motion preferences skip the added animation. Where the browser's View Transition API is unavailable, a short fade handles the change. No transition runs when answering questions or updating a score. Developer reference: [same-document view transitions](https://developer.chrome.com/docs/web-platform/view-transitions/same-document).

The landing page contains a slim navigation bar and three larger cards. The large hero heading, introduction, repeated research tagline and bottom card hint have been removed. Desktop cards use a wider landing canvas and larger portraits/icons; phones retain a full-width stacked layout. A screen-reader heading supplies the page title without adding visible copy. Save/reopen controls and the footer appear after a card is opened.

The supplied JCU campus photograph forms the landing-page backdrop. A charcoal gradient keeps the navigation clear, reveals the architecture around and below the cards, and fades the lower edge. The cards stay opaque and use their existing colours and typography. Opened pages return to the charcoal background, and the photograph returns with All paths. The original WebP is bundled unchanged in `static/jcu_campus.webp` and embedded as a CSS data URI at runtime, so no external image host or static-serving setting is needed.

### Meet Dr Khatamifar

The blue introduction card shows the supervisor's full name, current role and portrait before opening. Its profile panel contains a short introduction, research themes, prominent JCU research/publication and email links, and a button to continue to research fit. This is an introduction without a questionnaire or score ring.

The display-size headshot is embedded in `compass/portrait_data.py`, prepared from the [JCU profile's portrait](https://portfolio.jcu.edu.au/api/photos/JCU45775). Both the landing card and profile panel use its small data URI. This avoids deployment-path and static-serving dependencies. The original file may remain in an existing repository, but is no longer needed at runtime. Profile content was reviewed on 9 December 2026. The following two cards remain separate assessment stages.

### 1. PhD with me

A three-step enquiry check covers research interests, technical skills and qualifications. It reflects the supervisor's stated preferences:

- A research connection and relevant research preparation.
- Hands-on CFD experience and use of a solver such as ANSYS Fluent/CFX or OpenFOAM.
- Some coding experience and familiarity with AI, machine learning or neural networks.
- GPA **strictly above 85%**, using an appropriate percentage record or confirmed equivalent.
- At least **two published peer-reviewed journal papers**, with **three or more preferred**.
- An English proficiency certificate meeting JCU's current requirement, or a confirmed JCU exemption.

The eight-segment ring shows preferences described in the candidate's self-report. Unanswered areas are light grey. Answered areas use a single orange scale, from pale peach for developing preparation to deep orange for stronger preparation. It is not an admission score. Clicking a segment opens the relevant step. Suggestions appear in a compact expander.

The questions and large dial sit side by side on wide screens. The eight preparation areas span the page below them, arranged in four columns on desktop and fewer columns when space is limited. This avoids a tall legend in the narrow dial column and the empty space beneath the questions. Both the dial sectors and the full-width overview open the corresponding questions. Step-specific coaching stays below the form; the contact section follows the overview and perforated divider.

The email button prepares an editable enquiry to **mehdi.khatamifar2@jcu.edu.au**, summarising the actual selections and requesting a discussion/online interview. It uses `%20` for spaces and encoded CRLF line endings, so Outlook does not display form-style `+` separators. It does not send email, attach documents or book a meeting. Contact remains available when a candidate has gaps to discuss. The publication field is labelled **Number of published journal papers**.

### 2. Scholarship preparation

The scholarship card opens the original **21 detailed option-based questions**, viewed one area at a time: qualifications, GPA, thesis and outputs; research experience and skills; project quality and impact; and supervision and resources. The four published category maxima remain 50/20/15/15, and the planning calculations are unchanged. The live ring, progress indicators and previous/next controls keep the flow clear. Improvement suggestions, project help and the scoring explanation are collapsed by default.

Stage 1 preferences are separate from JCU's formal admission and scholarship rules. Counts of papers, technical skills and a completed enquiry ring do not automatically award scholarship points or establish eligibility.

## Appearance

The supplied palette is used throughout:

| Colour | Hex |
|---|---|
| Orange | `#F5542E` |
| Yellow | `#F2C327` |
| Green | `#008B6E` |
| Cyan | `#00AEDE` |
| Blue | `#0067AD` |

The reference-inspired design uses a charcoal backdrop, a blue supervisor card, a light research-fit card, an orange scholarship card, a perforated divider, perspective tilt and a 3D flip. The chosen path widens while the other two cards park at the edge. Reduced-motion preferences disable transitions. Front faces are keyboard-accessible buttons; Escape returns to all cards when focus is in the card header.

The opened pages now carry the same ticket treatment: a dotted seam with semicircular edge cut-outs below the header and a second seam before the actions or resources. The decorations do not receive focus or intercept clicks. Native form fields, scoring rings and expandable guidance remain usable across the seams.

The PhD card uses a CFD-inspired airflow icon in blue and cyan with an orange accent. Primary buttons are orange with dark text; secondary buttons are blue with white text. Disabled buttons remain muted and keyboard focus uses cyan. These colours, selected radios and progress fills are set explicitly in the app CSS so a different host theme does not turn them red. The summary badges above the research-fit questions have been removed; the preference thresholds remain in the questions and coaching. Research themes in the profile are shown as plain text.

Version 3.1 introduces raised, bevelled ring segments, a recessed centre dial and a fine completion track. The enlarged desktop dial is centred on the white workspace edge, so half extends over the charcoal background. The enquiry dial sits on the right edge and the scholarship dial on the left. On narrower screens the ring stays inside the panel and the form and ring stack vertically. Colours transition smoothly as answers change; unanswered and answered-low areas remain distinct. The small inner ticks show answer completion, while orange intensity shows preparation. Both the wedges and the labelled area buttons support navigation, and score changes are announced to screen readers.

### Typography

One shared type scale covers all three landing cards, their opened pages, native forms and ring labels, informed by the [Web Aloha typography guide](https://webaloha.co/website-typography-guide/). It uses Streamlit's bundled Source Sans font with local fallbacks, without an extra font download.

| Role | Default size at a 16 px browser base |
|---|---|
| Landing card titles | Fluid 32–44 px |
| Expanded card heading | Fluid 30–40 px |
| Form section heading | Fluid 24–28 px |
| Expanded card introduction | 18 px |
| Body, question labels, controls and action buttons | 18 px |
| Supporting text, compact navigation and ring area labels | 16 px |
| Short metadata and decorative overlines | 14 px |

Sizes use relative units. Body copy has a 1.65 line height, reading paragraphs are limited to 62 characters' approximate width, and headings use tighter spacing. The 18/16 px main/supporting sizes are retained on phones. Cards grow with their text, form fields can grow with enlarged text, and columns stack on small screens. The ring keeps its raised orange design; its HTML centre readout and completion line stay readable independently of the SVG size. The scale can be adjusted through the `--type-*` tokens in `compass/style.css`.

## Run locally

In the existing project environment:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Reading long answers

On a desktop, hover over a clipped dropdown answer or selected answer to let its text glide horizontally. It pauses at each end and returns to the beginning when the pointer leaves. Short answers stay still. The dropdown uses the app's cream background, dark text and blue focus highlight.

Single-choice menus wrap their answers onto multiple lines on phones, with keyboard navigation, or when reduced motion is enabled. Focusing a clipped selected answer with the keyboard or on a touch device shows its full text in a small preview. Escape dismisses the preview. Multi-select menus retain their native row layout and provide a preview of a clipped active choice for keyboard/touch use. Native typing, arrow keys, selection and scoring remain in place.

## Save and reopen

After opening any card, the bottom expander exports and restores a JSON profile. Data remains in the app session unless downloaded; there is no database or external AI call. The hosting provider handles normal connection/session data. Current exports use schema 3. Original detailed profiles can restore their scholarship choices. Version-2 profiles keep the enquiry and project details; their four broad self-ratings are cleared because they cannot establish the detailed answers.

## Customise

- `compass/candidate.py`: supervisor preferences, research topics, fit logic, email encoding and profile validation.
- `compass/content.py` and `compass/engine.py`: original detailed scholarship options, coaching and planning calculations.
- `streamlit_app.py`: the three-card navigation and two assessment stages.
- `compass/supervisor.py`: the short biography, role, affiliation, research themes and portrait helper.
- `compass/portrait_data.py`: the embedded display-size JCU portrait.
- `static/jcu_campus.webp`: the original supplied campus photo used by the landing backdrop.
- `compass/deck.js` and `compass/deck.css`: the animated cards, coordinated navigation, keyboard behaviour and responsive card layout. The deck uses Streamlit's light DOM option so the browser can match individual card snapshots; rings retain their isolated styles.
- `compass/ring.js` and `compass/ring.css`: the two ring modes and interactions.
- `compass/dropdown.js`: native answer hover scrolling and full-text previews.
- `compass/style.css` and `.streamlit/config.toml`: the five-colour visual design.

The personal enquiry stage remains separate from the restored scholarship questionnaire. Informational prompts point candidates to JCU's website. See `METHODOLOGY.md` for the original planning calculation and its assumptions.

## Verify

```bash
python -m unittest discover -s tests -v
```

Optional card and ring DOM checks, for development only:

```bash
npm install --no-save jsdom
node --test tests/test_ring.cjs tests/test_deck.cjs
```

The Python suite checks the card-controlled workspaces, retained answers and existing planning model. For an optional real-browser check:

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser_checks.py
python tests/motion_checks.py
```

These packages are for developer checks only; production still needs only the existing requirements. See `VALIDATION.md` for the checked viewports and behaviours.

## Sources

Supervisor research topics and contact: [JCU profile](https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2). Personal GPA/publication/skills preferences were supplied by the supervisor for this app.

Scholarship reference: [JCU rubric](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf), [scoring procedure](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure), [international scholarships](https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates), and [research priorities](https://www.jcu.edu.au/research).

Sources reviewed 9 December 2026. Formal supervision, admission, English requirements, overseas equivalence and funding are confirmed through review.
