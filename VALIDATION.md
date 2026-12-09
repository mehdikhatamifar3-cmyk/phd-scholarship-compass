# Version 2.1 validation

Checked 9 December 2026 using Python 3.12.16 and Streamlit 1.68.0.

**50 automated checks passed:**

- 10 Streamlit AppTest checks for both tabs, all 21 restored questions, navigation and answer retention, publication labelling, website guidance, reset and live-session migration.
- 20 candidate-model checks including GPA/paper boundaries, honest email summaries, `%20` spaces, CRLF line endings, preservation of literal plus signs, safe imports and old-profile migration.
- 15 original scoring/profile/report checks for the restored planning model.
- 5 ring DOM checks for colours, click/keyboard controls, labels, clean rerendering and correct question/preference counters.

The mailto regression check deliberately uses URI percent decoding rather than form decoding, so it detects the original plus-between-words bug. This is an encoding/roundtrip check; an Outlook desktop send was not performed. No email was sent.

The native app tests and DOM checks do not establish a live-browser visual review or a deployed GitHub/Streamlit version. The five-colour design is retained. Check the deployed layout and the local email client when releasing.

The update archive contains only files changed since version 2, with repository-relative paths. Software checks do not validate candidate self-reports or predict funding decisions.
