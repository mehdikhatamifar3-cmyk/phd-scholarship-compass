# Current two-stage planning model

Version 2.0. Source review: 9 December 2026.

## Stage 1: an enquiry profile

The first stage reflects Dr Mehdi Khatamifar's stated supervision preferences. It is a candidate's self-report for an initial discussion, not an automated admission decision.

There are eight equal visual segments: research connection, research preparation, CFD/solver experience, coding, AI/ML familiarity, GPA, published papers and English proficiency. The centre counts preferences described. It is not a score out of 100.

- CFD requires at least project experience and selection of a solver actually used.
- Basic scripting and introductory AI/ML familiarity meet the stated starting targets; more advanced answers remain useful context.
- The GPA target is **strictly greater than 85%**. An unconverted overseas GPA remains unexplored, rather than being converted or judged low. A stored percentage is ignored when the candidate chooses another grading scale.
- The published-paper minimum is **two**; **three or more is preferred**. Manuscripts under review do not count as published papers.
- A self-reported certificate meeting the current JCU requirement or a confirmed JCU exemption describes the English preference. The app does not validate certificates.
- Honours/research-master's/substantial master's-thesis descriptions indicate research preparation to discuss. Other pathways receive development guidance rather than an admission refusal.

Grey means not yet explored. Orange and yellow indicate developing preparation. Green means the candidate has described the relevant preference. Missing preferences never block the email contact or scholarship tab.

Email content is assembled from the actual selections. The candidate opens their own email client, edits the draft, attaches documents and decides whether to send. The app neither sends email nor schedules an interview.

## Stage 2: scholarship preparation

Four broad self-assessment choices replace the earlier 21-question interface. The published category maxima are 50 for academics, 20 for research skills, 15 for project and 15 for advisory team/environment.

| Area | Developing | Working / strong | Highest description |
|---|---|---|---|
| Academics | 0–37 | 37.5–42 | 42.5–50 |
| Research skills | 0–10 | 10–14.5 | 15–20 |
| Project | 0–7 | 7–11 | 11.5–15 |
| Team | 0–7 | 7–11 | 11.5–15 |

Academic ranges reflect the rubric's published bands. The simplified subranges for the other areas are app assumptions, not official JCU point schedules. An unknown area spans 0 to its maximum. Add the four lower endpoints and upper endpoints, then round outward to whole numbers. A completely blank profile displays no numeric estimate. The range is not a statistical confidence interval or a prediction of scholarship success.

The stage-1 fit count, paper count and GPA are not automatically converted into stage-2 marks. The candidate must consider the full academic/research profile. In particular, JCU's published top GPA description includes 85%, whereas the supervisor's personal target is strictly above 85%; these are separate criteria.

Project wording and selecting a theme do not establish strategic fit. Coaching prompts encourage real impact, collaboration, stronger research outputs and discussion of supervision/resources. Formal review still considers qualification equivalence, relative opportunity, project detail, priority schemes, competition and available funding.

The app's current runtime model is `compass/candidate.py`. Retained earlier modules are not used to calculate the two-stage interface.
