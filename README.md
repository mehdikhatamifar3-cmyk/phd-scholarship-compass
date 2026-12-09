# PhD Scholarship Compass

A complete Streamlit app for prospective PhD candidates to explore their preparation for JCU research scholarships. An interactive four-segment ring moves from red through amber to green as self-reported preparation strengthens. Unexplored areas stay grey.

**Independent and unofficial. Suggestions and exploratory estimates only—not a JCU assessment, supporting evidence, an eligibility decision, a rank or scholarship odds.**

## What is included

- Clickable ring with the published 50 / 20 / 15 / 15 category weights.
- 21 guided questions across academics, research skills, project and advisory team.
- Uncertainty-aware planning ranges rather than an exact predicted mark.
- Personalised next steps: research collaboration, stronger analysis, writing, project impact, strategic fit, funding, supervision and resources.
- A project-title and impact-statement workshop, with JCU research links.
- Neutral options for unavailable class ranks and inapplicable awards.
- JSON progress save/restore, Markdown plans, and standalone printable HTML plans that can be saved as PDF.
- A fictional example profile, reset control and published methodology.
- No API key, external AI service, database, frontend build or paid library.
- Behavioural tests and Streamlit app tests.

## Fastest deployment: GitHub → Streamlit

1. Extract the ZIP on your computer. Open the `phd-scholarship-compass` folder.
2. Create a GitHub repository, for example `phd-scholarship-compass`.
3. Upload the **contents** of that folder to the repository. Do not upload the ZIP itself. Preserve the `compass/`, `.streamlit/` and `tests/` folders. `streamlit_app.py` and `requirements.txt` should appear at the repository root.
4. At <https://share.streamlit.io/>, sign in, connect GitHub, and create an app from that repository.
5. Select the repository, branch (usually `main`) and entry point **`streamlit_app.py`**. In Advanced settings, choose **Python 3.12**. No secrets are needed.
6. Deploy and share the resulting app URL with candidates.

If you uploaded the enclosing folder instead, use `phd-scholarship-compass/streamlit_app.py` as the entry point and ensure Streamlit finds the requirements file. Uploading the contents to the repository root is simpler.

Official deployment guide: <https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy>

## Run locally

Use Python 3.12 (recommended).

```bash
python -m venv .venv
```

Activate the environment:

- Windows: `.venv\Scripts\activate`
- macOS / Linux: `source .venv/bin/activate`

Then:

```bash
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Open the localhost URL shown in the terminal. The only direct runtime dependency is the tested Streamlit version in `requirements.txt`.

## How the scoring works

The four outer maxima come from JCU's published assessment framework. All internal question weights, answer-to-level mappings, uncertainty margins, action ordering and academic planning ceilings are **app design assumptions**. The model is not calibrated against JCU panel decisions. The range is not a confidence interval.

An unanswered item widens the range rather than being treated as a failure. A neutral rank/award is omitted from its area's internal calculation. Publication status and project-workshop wording do not add automatic points. A strong thesis or report can be described without a journal paper.

Read [METHODOLOGY.md](METHODOLOGY.md) before presenting this as a planning tool. The same explanation is visible in the app.

## Customise

- `compass/content.py`: questions, labels, suggestions, JCU source URLs, examples and review date.
- `compass/engine.py`: transparent planning calculations and suggestion ordering.
- `compass/ring.js` and `compass/ring.css`: the accessible interactive ring.
- `compass/style.css` and `.streamlit/config.toml`: appearance and theme.
- `streamlit_app.py`: interface, workflow and downloads.
- `compass/reports.py`: downloadable plan wording.

The title workshop uses templates; it does not call an AI model or analyse scientific novelty. Selecting a JCU theme never automatically verifies alignment. International and domestic context changes guidance context, not the numerical model. The app covers the four standard framework categories, not separate scoring systems for externally funded schemes or JCU Singapore awards.

## Verify

```bash
python -m unittest discover -s tests -v
```

The suite checks uncertainty, ceilings, neutral answers, publication handling, safe profile import/export, HTML escaping, navigation, saved answers and reset. Open the running app once to verify the browser-only ring interaction after any frontend changes.

Optional JavaScript DOM checks (Node.js and `jsdom` are for development tests only; Streamlit deployment does not need them):

```bash
npm install --no-save jsdom
node --test tests/test_ring.cjs
```

These additional checks cover segment colours, displayed ranges, pointer and keyboard navigation, accessible labels and clean rerendering. They do not replace a real browser layout check.

## Privacy and operation

There are no names or contact-detail fields, database writes, analytics scripts or external AI calls. Answers reside in the app's running session; reloading or closing can lose them. Candidates can download a JSON profile and restore it later. A hosting provider still handles normal network and session information. Do not put candidate profiles or personal reports into the public GitHub repository. The supplied `.gitignore` excludes the standard exported filenames.

Source review: **9 December 2026**. This app does not automatically refresh university policies, deadlines, grade conversions or funding information. Review the official pages before each intake and update the review date. Only JCU can assess overseas equivalence and make admission or scholarship decisions.

## Official sources

- [Scholarship scoring procedure](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure)
- [Detailed assessment rubric](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf)
- [Assessment framework, Appendix 1](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure/Appendix-1-HDR-Scholarship-Applicant-Assessment-Framework.pdf)
- [Primary Advisor Statement](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/primary-advisor-statement)
- [International HDR scholarships](https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates)
- [JCU research](https://www.jcu.edu.au/research)

No JCU logo or claim of university endorsement is included.
