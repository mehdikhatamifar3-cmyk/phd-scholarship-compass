# Two-stage planning model — version 3.9

Source review: 9 December 2026.

Version 3.9 coordinates return and page-switch animations with Streamlit's native workspace replacement. Cards and paper use matched browser snapshots; a short fade is available without that browser API. The original opening flip is retained. This changes navigation presentation and focus handling only. Questions, preferences, colours, typography, photographs, saved profiles, email drafts and both preparation calculations are unchanged.

Version 3.8 separates the enquiry dial from its navigation legend. The questions and dial share the top row; the eight clickable preparation areas span the page below. This removes the tall side legend that created empty space under the questions. Both views use the same preparation data and navigation callbacks. A user-supplied campus photo, bundled unchanged, adds a shaded landing-only background. These are presentation changes; preferences, scholarship calculations, profiles, email encoding and candidate data are unchanged.

Version 3.7 changes only answer readability: overflowing native dropdown labels and selected values scroll on desktop hover; single-choice answers wrap for keyboard/touch/reduced-motion use, with a full-answer preview where needed. Native option codes, candidate data, question wording, weights, calculations and suggested actions are unchanged.

## Card navigation

Three ticket-style cards provide an introduction and two assessment stages. The blue supervisor card opens a profile panel with a portrait, biography, research themes, JCU profile/publication link and email link. It has no assessment inputs or score ring. The two existing cards open research-fit questions and scholarship preparation.

The minimal landing view shows only the slim navigation bar and enlarged cards. The hero copy, repeated research tagline and card hint are removed. Progress tools and the footer appear after opening a card. The landing canvas expands independently of the opened-workspace width, preserving the existing ring alignment. This changes presentation only.

Version 3.6 applies the same readable type roles throughout: 18 px main text and form labels, 16 px supporting text and compact navigation, and 14 px metadata at a standard 16 px browser root. Text can reflow with user enlargement. Dotted seams and semicircular edge cut-outs separate each opened page's header, main content and action/resource area. These decorative elements do not intercept input or change any preparation strength, question weight or score range.

Opening a card flips its front face and widens the selection while parking the other two cards in a side column. The corresponding native Streamlit workspace appears below the expanded header. Parked cards switch paths, and All paths returns to the landing layout. On mobile, parked cards become short navigation buttons, stacking when space is limited. Animation is disabled for reduced-motion preferences. The display portrait is embedded in the app as a small data URI, without a static route or external image request; the app does not upload candidate data to the research-profile website.

Version 3.4 replaces the atom-style PhD card icon with a CFD airflow graphic, applies the app's orange/blue colours directly to native action controls, removes the passive summary badges above the research-fit form, and presents profile research themes as plain text. These presentation changes do not change any criteria or scores.

This is a presentation and navigation update. The enquiry preferences, original scholarship calculations, corrected mailto encoding and schema-3 profiles are unchanged. Answer dictionaries are kept independently of the visible widgets so switching cards does not discard selections.

## Stage 1: the personal enquiry profile

Eight equal visual segments cover research connection, research preparation, CFD/solver experience, coding, AI/ML familiarity, GPA, published papers and English proficiency. The centre counts preferences described in the candidate's answers; it is not a score out of 100 or an admission decision.

The supervisor's targets are unchanged: project experience with CFD and an actual solver; some coding; familiarity with AI/ML; GPA strictly above 85%; at least two published journal papers, with three preferred; and a suitable English certificate or confirmed JCU exemption. Other qualification pathways receive development guidance. An unconverted overseas GPA stays unexplored. Missing preferences do not block contact or the scholarship tab.

The publication heading is **Number of published journal papers**. Email summaries use neutral labels for the candidate's actual grades and paper count. The draft is URI encoded with `%20` spaces and CRLF line endings; literal plus signs in a solver name are encoded as `%2B`. No email is sent and no interview is booked by the app.

Informational guidance directs candidates to JCU's website for current requirements and qualification information.

## Stage 2: the restored detailed questionnaire

The original 21 option-based questions and original `compass/engine.py` calculation are restored. Only one area is displayed at a time. The published outer category maxima remain 50 for academics, 20 for research skills, 15 for project and 15 for team/environment.

Most answers map to levels 0–4. The grade question maps the three bands to levels 2, 3 and 4. These mappings and the following internal question weights are app assumptions:

| Area | Internal weights |
|---|---|
| Academics | qualification 18; grades 30; thesis 24; outputs 20; standing 5; recognition 3 |
| Skills | thinking 30; writing 30; experience 25; methods 15 |
| Project | question 20; alignment 25; impact 25; internship 10; funding 20 |
| Team | supervision 20; expertise 20; mentoring 20; team_research 20; resources 15; ecr 5 |

For a known level L, use x = L/4. Its lower fraction is max(0, x−0.10), and upper fraction min(1, x+0.10). An unknown answer spans 0–1. Neutral class-rank and award answers are excluded from the denominator. Combine these fractions with the internal question weights and scale by the area's outer maximum.

The academic calculation retains conservative **app-only ceilings** of 37, 42 or 50, inspired by the rubric's academic descriptions. Known grades ≤74%, or a qualification/pathway still developing, use a ceiling of 37. Grades 75–84% or the Honours IIA/comparable preparation choice use 42. Otherwise the ceiling is 50; unknown answers do not impose a lower ceiling. Where known selections imply different ceilings, use the lower. These are not compulsory JCU scoring rules or admission limits.

Add the four lower endpoints and upper endpoints and round outward to whole numbers. A blank profile displays no numerical estimate. The ±0.10 allowance is a sensitivity assumption, not a statistical confidence interval. The model is not calibrated against scholarship-panel decisions.

The fit ring and scholarship range remain separate. Paper counts, solver names, theme selection and project wording do not automatically add scholarship points. JCU's published top GPA description includes 85%; the supervisor's personal preference is strictly above 85%.

## Colour and coaching

Each scholarship segment's angle follows the outer category weight. Colour follows the internal average of known answers, with the academic planning ceiling applied. Unanswered areas are light grey. Known answers use an orange-only scale: pale peach at the lower end, the app orange at 0.75 strength and deeper orange at full strength. An answered zero is pale peach, so it remains distinct from missing information. The centre and the fine inner tick track show answer completion, which is separate from preparation strength. The fit ring uses eight equal segments and counts preferences rather than questions or marks.

The raised faces, shadows, desktop overlap and smooth colour transitions are visual treatments only. They do not add points or change the meaning of a range. The dial is centred on the card edge on screens at least 1100 px wide; on smaller screens it remains inside the workspace. Retained SVG nodes preserve keyboard focus during answer updates, and a live status region announces changes to the centre value.

Version 3.2 adjusts typography and spacing. Shared relative size tokens cover body text, form labels, supporting text and headings. The ring's centre readout uses HTML over the SVG hub, while the answer-completion line sits below the graphic. These labels resize independently of the drawn wedges. On very narrow dials or with enlarged text, duplicate centre context is reduced; the visible heading, area labels, completion line and live status still supply that context. No question mappings, weights, ranges or preparation strengths change.

The original coaching prompts identify development actions from unknown or lower-level choices. Up to three relevant suggestions are shown in an expander for the current area. They promise no additional marks or funding outcome. Formal review still considers qualifications, opportunity, project detail, priority schemes, competition and available funding.

## Saved profiles

New exports use schema 3. Detailed choices persist across area changes. Original schema-1 scholarship profiles can restore their detailed selections. Schema-2 profiles preserve fit and project information but reset the four broad self-ratings; those ratings cannot safely be translated into 21 individual answers. A live update applies the same principle to the prior two-stage session state.
