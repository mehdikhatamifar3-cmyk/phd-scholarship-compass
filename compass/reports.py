"""Exports of self-reported answers and suggestions, never official evidence."""

from datetime import date
from html import escape
import re

from .content import AREAS, QUESTIONS, SOURCES, DISCLAIMER, CHECKED_ON, MODEL_VERSION
from .engine import assess, action_plan, option_for, preparation_label

def markdown_report(answers, context, done=()):
    result = assess(answers)
    lines = ["# PhD Scholarship Compass", "", "## Personal preparation plan", "", DISCLAIMER, "", f"Created: {date.today().isoformat()} · Planning model {MODEL_VERSION} · Source review: {CHECKED_ON}", "", "This export records self-reported preparation. It is not supporting evidence, a JCU score, an eligibility decision or an offer prediction.", "", f"Questions explored: {result.answered}/{result.total}"]
    if result.started:
        lines += [f"Exploratory planning range: {result.low}–{result.high}/100.", "This uncalibrated range includes unresolved answers and an app-defined sensitivity margin. It is not a statistical confidence interval."]
    else:
        lines += ["No planning score yet. Start by exploring the questions."]
    lines += ["", "## Four preparation areas", ""]
    for area, r in zip(AREAS, result.areas):
        lines.append(f"- {area.title}: {r.low:.0f}–{r.high:.0f}/{area.maximum}; {preparation_label(r.strength)}; {r.answered}/{r.total} explored.")
    lines += ["", "## Context", ""]
    for key, value in context.items():
        if value and value not in ("Not selected yet", "Not checked yet"):
            lines.append(f"- {key.replace('_',' ').capitalize()}: {value}")
    lines += ["", "## Suggested next steps", ""]
    actions = action_plan(answers, context)
    if not actions:
        lines.append("The selected areas look well developed. Ask your advisor to challenge the self-assessment, confirm resources and review the actual application.")
    for i, item in enumerate(actions, 1):
        mark = "Completed in your checklist" if item['id'] in done else "To explore"
        lines += [f"### {i}. {item['title']}", "", f"{item['timing']} · {mark}", "", item['action'], "", f"Material to discuss: {item['prepare']}", ""]
    lines += ["## Your selections", ""]
    for area in AREAS:
        lines += [f"### {area.title}", ""]
        for q in QUESTIONS:
            if q.area == area.id:
                lines.append(f"- {q.label} **{option_for(q.id, answers.get(q.id, 'unknown')).label}**")
        lines.append("")
    lines += ["## Understanding the estimate", "", "Only the four outer category weights (50/20/15/15) come from JCU. Internal question weights, 0–4 levels, sensitivity margins, coaching priorities and conservative academic ceilings are app assumptions. Unknown answers widen the range. Unavailable ranks and awards can be left neutral. Journal counts, theme selection and title wording do not add automatic points. Actual admission, grade equivalence, ranking and funding decisions belong to JCU.", "", "## Official sources", ""]
    lines += [f"- [{name}]({url})" for name, url in SOURCES]
    return '\n'.join(lines) + '\n'

def printable_report(answers, context, done=()):
    """Safe standalone HTML; user-supplied text is always escaped."""
    blocks = []
    for line in markdown_report(answers, context, done).splitlines():
        if line.startswith('### '): blocks.append(f'<h3>{escape(line[4:])}</h3>')
        elif line.startswith('## '): blocks.append(f'<h2>{escape(line[3:])}</h2>')
        elif line.startswith('# '): blocks.append(f'<h1>{escape(line[2:])}</h1>')
        elif line.startswith('- '):
            content = line[2:]
            match = re.fullmatch(r'\[([^\]]+)\]\((https://[^\s)]+)\)', content)
            if match: content = f'<a href="{escape(match[2], quote=True)}">{escape(match[1])}</a>'
            else: content = escape(content).replace('**', '')
            blocks.append(f'<p class="item">• {content}</p>')
        elif line: blocks.append(f'<p>{escape(line)}</p>')
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PhD Scholarship Compass — personal plan</title><style>body{max-width:850px;margin:40px auto;padding:0 25px;font:15px/1.75 system-ui,sans-serif;color:#213b4b}h1{color:#146e70;font-size:32px}h2{margin-top:35px;font-size:21px;border-bottom:1px solid #dce5e9;padding-bottom:8px}h3{font-size:17px;margin-top:23px}.item{margin:6px 0 6px 15px}a{color:#0c7778;overflow-wrap:anywhere}.print{border:0;border-radius:8px;padding:10px 18px;background:#147e7b;color:white;cursor:pointer}@media print{body{margin:0;max-width:none;font-size:11px}.print{display:none}h2,h3{break-after:avoid}a{color:inherit}}</style></head><body><button class="print" onclick="window.print()">Print / save as PDF</button>''' + ''.join(blocks) + '</body></html>'
