# PhD with Dr Mehdi Khatamifar

A simpler, personal Streamlit app for candidates considering a PhD with [Dr Mehdi Khatamifar at JCU](https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2).

## Install this update

This update ZIP contains **only changed and new files**. Extract its contents over your existing app/repository root, preserving the `compass/`, `tests/` and `.streamlit/` paths. Replace matching files and add the new ones. Keep the existing `requirements.txt` and other files.

Commit the changed files to GitHub. Streamlit Community Cloud will pick up the repository update. The entry point remains **`streamlit_app.py`** and the tested runtime is **Python 3.12 / Streamlit 1.68.0**. No new Python dependencies, secrets or API keys are required.

## Two stages

### 1. PhD with me

A three-step enquiry check covers research interests, technical skills and qualifications. It reflects the supervisor's stated preferences:

- A research connection and relevant research preparation.
- Hands-on CFD experience and use of a solver such as ANSYS Fluent/CFX or OpenFOAM.
- Some coding experience and familiarity with AI, machine learning or neural networks.
- GPA **strictly above 85%**, using an appropriate percentage record or confirmed equivalent.
- At least **two published peer-reviewed journal papers**, with **three or more preferred**.
- An English proficiency certificate meeting JCU's current requirement, or a confirmed JCU exemption.

The eight-segment ring shows preferences described in the candidate's self-report. Unexplored areas are grey, developing areas orange/yellow and described preferences green. It is not an admission score. Clicking a segment opens the relevant step. Suggestions appear in a compact expander.

The email button prepares an editable enquiry to **mehdi.khatamifar2@jcu.edu.au**, summarising the actual selections and requesting a discussion/online interview. It does not send email, attach documents or book a meeting. Contact remains available when a candidate has gaps to discuss.

### 2. Scholarship preparation

The second tab has four short self-assessment descriptions, viewed one area at a time. The four published category maxima remain 50/20/15/15. The ring shows an indicative planning range and concise improvement suggestions. Project-development help and the explanation of assumptions are collapsed by default.

Stage 1 preferences are separate from JCU's formal admission and scholarship rules. Counts of papers, technical skills and a green enquiry ring do not automatically award scholarship points or establish eligibility.

## Appearance

The supplied palette is used throughout:

| Colour | Hex |
|---|---|
| Orange | `#F5542E` |
| Yellow | `#F2C327` |
| Green | `#008B6E` |
| Cyan | `#00AEDE` |
| Blue | `#0067AD` |

The design has two main tabs, no sidebar form, shorter panels, compact ring legends, responsive styles and light motion. Reduced-motion preferences are respected.

## Run locally

In the existing project environment:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

## Save and reopen

The bottom expander exports and restores a JSON profile. Data remains in the app session unless downloaded; there is no database or external AI call. The hosting provider handles normal connection/session data. This redesigned version uses profile schema 2; old general-planner profiles are not imported.

## Customise

- `compass/candidate.py`: supervisor preferences, research topics, fit logic, email draft, scholarship bands and profile validation.
- `streamlit_app.py`: the two-stage workflow.
- `compass/ring.js` and `compass/ring.css`: the two ring modes and interactions.
- `compass/style.css` and `.streamlit/config.toml`: the five-colour visual design.

The app now uses `candidate.py` for both stages. Older general-planner modules can remain in the repository without affecting this interface. See `METHODOLOGY.md` for the current estimate, which replaces the earlier detailed-question model in the interface.

## Verify

```bash
python -m unittest discover -s tests -v
```

Optional ring DOM checks, for development only:

```bash
npm install --no-save jsdom
node --test tests/test_ring.cjs
```

The Python suite includes the new enquiry journey and the retained general-planner compatibility tests. See `VALIDATION.md` for tested behaviour and the browser-review limitation.

## Sources

Supervisor research topics and contact: [JCU profile](https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2). Personal GPA/publication/skills preferences were supplied by the supervisor for this app.

Scholarship reference: [JCU rubric](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf), [scoring procedure](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure), [international scholarships](https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates), and [research priorities](https://www.jcu.edu.au/research).

Sources reviewed 9 December 2026. Formal supervision, admission, English requirements, overseas equivalence and funding are confirmed through review.
