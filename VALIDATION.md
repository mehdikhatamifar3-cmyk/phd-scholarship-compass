# Version 2 validation

Checked 9 December 2026 using Python 3.12.16 and Streamlit 1.68.0.

**41 automated checks passed:**

- 6 Streamlit AppTest checks for the two-tab layout, complete enquiry path, step retention, scholarship area retention, reset and grading-scale changes.
- 15 current-model checks for strict GPA boundaries, the two-paper minimum, CFD plus solver experience, coding/AI expectations, English status, honest email drafts, bounded scholarship ranges, safe profile roundtrips and invalid data rejection.
- 15 retained compatibility checks for the earlier modules.
- 5 JavaScript DOM checks for palette colours, ring/card/keyboard navigation, accessible labels, rerendering and the eight-preference fit mode.

The Streamlit server started successfully. Tests exercise the native app and ring DOM/event logic; they do not establish a live browser visual review or a deployment to GitHub/Streamlit. Verify the desktop/phone layout and mail-client opening after deployment.

The archive is a delta against the original package: only new or byte-changed files are included, with repository-relative paths. Unchanged files and dependencies are omitted.

Software checks do not validate self-reports or scholarship estimates against panel decisions.
