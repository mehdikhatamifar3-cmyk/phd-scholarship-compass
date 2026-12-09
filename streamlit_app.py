"""Run with: python -m streamlit run streamlit_app.py"""

from pathlib import Path
from html import escape

import streamlit as st

from compass.content import (
    AREAS, AREA_BY_ID, QUESTIONS, CHECKED_ON, DISCLAIMER, SOURCES,
    EXAMPLES, MODEL_VERSION,
)
from compass.engine import assess, action_plan, preparation_label
from compass.profiles import (
    CONTEXT_DEFAULTS, ENUMS, blank_answers, example_profile, serialise, parse_profile,
)
from compass.reports import markdown_report, printable_report

ROOT = Path(__file__).parent
ASSETS = ROOT / "compass"
st.set_page_config(page_title="PhD Scholarship Compass", page_icon="🧭", layout="wide", initial_sidebar_state="expanded")
st.markdown(f"<style>{(ASSETS / 'style.css').read_text()}</style>", unsafe_allow_html=True)

st.session_state.setdefault("answers", blank_answers())
st.session_state.setdefault("context", dict(CONTEXT_DEFAULTS))
st.session_state.setdefault("done", set())
st.session_state.setdefault("active_area", "academic")

def change_area(area):
    st.session_state.active_area = area

def ring_change():
    selected = st.session_state.get("compass_ring", {}).get("area")
    if selected in AREA_BY_ID:
        change_area(selected)

def save_answer(qid):
    st.session_state.answers[qid] = st.session_state[f"q_{qid}"]

def save_context(name):
    st.session_state.context[name] = st.session_state[f"ctx_{name}"]

def save_done(action_id):
    if st.session_state[f"action_{action_id}"]:
        st.session_state.done.add(action_id)
    else:
        st.session_state.done.discard(action_id)

def replace_profile(answers, context, done):
    for key in list(st.session_state):
        if key.startswith(("q_", "ctx_", "action_")) or key == "compass_ring":
            del st.session_state[key]
    st.session_state.answers = dict(answers)
    st.session_state.context = dict(context)
    st.session_state.done = set(done)
    st.session_state.active_area = "academic"

def restore_profile():
    uploaded = st.session_state.get("profile_upload")
    if uploaded is None:
        st.session_state.import_message = (False, "Select a saved Compass JSON profile first.")
        return
    try:
        replace_profile(*parse_profile(uploaded.getvalue()))
        st.session_state.import_message = (True, "Your saved profile has been restored.")
    except ValueError as exc:
        st.session_state.import_message = (False, str(exc))

def select_context(name, label, help=None):
    key = f"ctx_{name}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.context[name]
    return st.selectbox(label, ENUMS[name], key=key, on_change=save_context, args=(name,), help=help)

def text_context(name, label, placeholder="", area=False):
    key = f"ctx_{name}"
    if key not in st.session_state:
        st.session_state[key] = st.session_state.context[name]
    widget = st.text_area if area else st.text_input
    return widget(label, key=key, max_chars=1000, placeholder=placeholder, on_change=save_context, args=(name,))

ring = st.components.v2.component(
    name="scholarship_compass_ring",
    html='<div id="compass-ring"></div>',
    css=(ASSETS / "ring.css").read_text(),
    js=(ASSETS / "ring.js").read_text(),
)

with st.sidebar:
    st.markdown("### 🧭 Compass")
    st.caption("A clearer path to a stronger application.")
    select_context("applicant_type", "Applicant type")
    select_context("discipline", "Research field")
    with st.expander("Optional publication context"):
        select_context("publication_status", "Your current paper status", "This does not award fixed points. It helps tailor suggestions.")
    with st.expander("Save or reopen your progress"):
        st.caption("No account needed. Download a JSON profile, then restore it here on a later visit.")
        st.download_button("Save my progress", serialise(st.session_state.answers, st.session_state.context, st.session_state.done), "compass_profile.json", "application/json", width="stretch")
        st.file_uploader("Saved Compass profile", type=["json"], key="profile_upload")
        st.button("Restore profile", on_click=restore_profile, width="stretch")
        if "import_message" in st.session_state:
            good, msg = st.session_state.import_message
            (st.success if good else st.error)(msg)
    c1, c2 = st.columns(2)
    c1.button("Try example", on_click=replace_profile, args=example_profile(), width="stretch", help="Loads a fictional engineering profile and replaces the current selections.")
    c2.button("Start fresh", on_click=replace_profile, args=(blank_answers(), dict(CONTEXT_DEFAULTS), set()), width="stretch", help="Clears the current session's selections. Save your progress first if needed.")
    st.divider()
    st.caption("Independent and unofficial. JCU makes all admission, grade-equivalence and funding decisions.")
    st.caption("Answers stay in this running app session unless you download them. No database, external AI service or document upload is used. The hosting provider processes normal connection/session data.")
    st.markdown(f'<p class="source-note">Source review: {CHECKED_ON}<br>Planning model {MODEL_VERSION}</p>', unsafe_allow_html=True)

answers = st.session_state.answers
context = st.session_state.context
result = assess(answers)
actions = action_plan(answers, context)

st.markdown('''<div class="hero"><div class="eyebrow">YOUR NEXT CHAPTER STARTS WITH A PLAN</div><h1>PhD Scholarship Compass</h1><p>Explore your preparation, spot the gaps and choose useful next steps for a JCU research scholarship application.</p><span class="badge">JCU-informed · independent planning tool</span></div>''', unsafe_allow_html=True)
st.markdown(f'<div class="notice">{escape(DISCLAIMER)}</div>', unsafe_allow_html=True)

profile_tab, plan_tab, workshop_tab, method_tab = st.tabs(["Explore your profile", "Your action plan", "Project workshop", "How estimates work"])

with profile_tab:
    left, right = st.columns([0.95, 1.35], gap="large")
    with left:
        with st.container(border=True):
            ring(
                key="compass_ring",
                data={"active": st.session_state.active_area, "answered":result.answered, "total":result.total,
                      "started":result.started, "low":result.low, "high":result.high,
                      "areas":[{"id":a.id, "title":a.title, "short":a.short, "maximum":a.maximum,
                                "answered":r.answered, "total":r.total, "strength":r.strength,
                                "label":preparation_label(r.strength)} for a,r in zip(AREAS,result.areas)]},
                on_area_change=ring_change,
            )
        st.caption("Click any coloured segment or area card to open its questions. Your answers update the ring immediately.")
        if result.started:
            st.caption("The range includes unanswered areas. As you explore, uncertainty reduces. It is not a confidence interval or an estimate of your scholarship chances.")
        else:
            st.info("Begin with the area you know best. Leave anything uncertain unanswered.", icon="💡")
    with right:
        current = AREA_BY_ID[st.session_state.active_area]
        current_index = next(i for i,a in enumerate(AREAS) if a.id == current.id)
        current_result = result.areas[current_index]
        with st.container(border=True):
            st.markdown(f'<div class="section-kicker">AREA {current_index+1} OF 4 · {current.maximum}% OF THE PUBLISHED FRAMEWORK</div>', unsafe_allow_html=True)
            st.subheader(current.title)
            st.caption(current.intro)
            st.progress(current_result.answered / current_result.total, text=f"{current_result.answered} of {current_result.total} questions explored")
            for q in QUESTIONS:
                if q.area != current.id:
                    continue
                key = f"q_{q.id}"
                if key not in st.session_state:
                    st.session_state[key] = answers[q.id]
                labels = {o.code:o.label for o in q.options}
                st.selectbox(q.label, list(labels), format_func=labels.get, key=key, help=q.help, on_change=save_answer, args=(q.id,))
            if current.id == "academic":
                st.caption("No official class rank or applicable award? The neutral selections avoid treating those as weaknesses in this planner.")
                with st.expander("A note about your grading scale"):
                    text_context("grade_note", "Optional grading context", "For example: GPA reported on a 4-point scale; JCU equivalence not yet confirmed.", area=True)
                    st.caption("Writing a note does not change the score. Ask GRS to confirm how your results should be interpreted.")
            a, b = st.columns(2)
            a.button("← Previous area", disabled=current_index==0, on_click=change_area, args=(AREAS[max(0,current_index-1)].id,), width="stretch")
            b.button("Next area →", disabled=current_index==3, on_click=change_area, args=(AREAS[min(3,current_index+1)].id,), width="stretch", type="primary")
        if current_result.strength is not None:
            st.markdown(f'<div class="area-caption"><b>{escape(preparation_label(current_result.strength))}</b> · Exploratory area range: {current_result.low:.0f}–{current_result.high:.0f} / {current.maximum}. Suggestions are in “Your action plan”.</div>', unsafe_allow_html=True)

with plan_tab:
    st.subheader("A few useful next moves")
    st.caption("These suggestions follow your selections. Choose a manageable action, then discuss it with a prospective advisor. Checking an action does not award extra points.")
    if not result.started:
        st.info("Explore your profile to personalise these suggestions. The starting list below shows questions to investigate.")
    m1, m2, m3 = st.columns(3)
    known = [r for r in result.areas if r.strength is not None]
    focus = AREA_BY_ID[min(known,key=lambda r:r.strength).id].short if known else "Choose an area"
    for col, value, label in [(m1, f"{result.low}–{result.high}" if result.started else "—", "Exploratory range / 100"), (m2,f"{result.answered}/{result.total}","Questions explored"), (m3,focus,"An area to strengthen")]:
        col.markdown(f'<div class="summary-metric"><b>{escape(value)}</b><span>{escape(label)}</span></div>', unsafe_allow_html=True)
    st.write("")
    filter_area = st.selectbox("Focus your suggestions", ["All areas"] + [a.title for a in AREAS], key="plan_filter")
    visible = [x for x in actions if filter_area == "All areas" or AREA_BY_ID[x['area']].title == filter_area]
    show_all = st.toggle("Show all suggestions", value=False, key="show_all_actions")
    if len(visible) > 6 and not show_all:
        st.caption(f"Showing the first 6 of {len(visible)} suggestions. Your downloaded plan includes the full list.")
        visible = visible[:6]
    if not visible:
        st.success("Your selections describe well-developed preparation in this area. Ask your advisor to challenge the assessment and review the actual application.")
    for i, item in enumerate(visible, 1):
        with st.container(border=True):
            pending = item['reason'] == "Not explored yet"
            st.markdown(f'<span class="action-tag {"pending" if pending else ""}">{escape(AREA_BY_ID[item["area"]].short)} · {escape(item["timing"])}</span><div class="action-title">{i:02d} · {escape(item["title"])}</div>', unsafe_allow_html=True)
            st.write(item['action'])
            st.caption(f"Something to prepare: {item['prepare']}")
            key = f"action_{item['id']}"
            if key not in st.session_state:
                st.session_state[key] = item['id'] in st.session_state.done
            st.checkbox("I have worked through this suggestion", key=key, on_change=save_done, args=(item['id'],))
    st.divider()
    st.markdown("**Checks to discuss separately**")
    st.caption("These checks do not add points and this app does not decide eligibility.")
    c1, c2, c3 = st.columns(3)
    with c1: select_context("admission_check", "Admission / overseas equivalence")
    with c2: select_context("english_check", "English requirement or exemption")
    with c3: select_context("advisor_check", "Prospective advisor support")
    if context["admission_check"] != "Confirmed by JCU":
        st.caption("Ask GRS to confirm your admission pathway and academic equivalence before relying on a score estimate.")
    st.divider()
    st.markdown("**Take your plan with you**")
    dl1, dl2, dl3 = st.columns(3)
    dl1.download_button("Download readable plan", markdown_report(answers,context,st.session_state.done), "my_compass_plan.md", "text/markdown", width="stretch")
    dl2.download_button("Download print / PDF version", printable_report(answers,context,st.session_state.done), "my_compass_plan.html", "text/html", width="stretch", help="Open the downloaded HTML file in your browser, then select Print / save as PDF.")
    dl3.download_button("Save answers to reopen", serialise(answers,context,st.session_state.done), "compass_profile.json", "application/json", width="stretch")

with workshop_tab:
    st.subheader("Make the project easier to explain")
    st.caption("This is a writing workshop, not an automated assessment of novelty, impact or strategic fit. Entries here do not add points.")
    wl, wr = st.columns([1.05,1],gap="large")
    with wl:
        with st.container(border=True):
            text_context("topic", "Your topic", "For example: battery thermal management")
            text_context("method", "The approach you could realistically use", "For example: CFD supported by experiments")
            text_context("beneficiary", "Who might use the results?", "For example: operators of regional energy storage")
            text_context("outcome", "What useful change could the results support?", "For example: safer operation during hot weather")
            select_context("theme", "A possible JCU research connection")
            text_context("alignment_note", "Explain the genuine connection", "Which problem, place, research group or College priority does the work connect to?", area=True)
    with wr:
        st.markdown('<div class="section-kicker">BUILD A CONCEPT, THEN A TITLE</div>',unsafe_allow_html=True)
        topic, method, beneficiary, outcome = (context[k].strip() for k in ("topic","method","beneficiary","outcome"))
        if topic and method:
            title = f"{topic[0].upper()+topic[1:]}: {method[0].lower()+method[1:]}"
            if outcome: title += f" to support {outcome}"
            st.markdown("**A starting title to refine**")
            st.write(title)
            st.caption("This is a simple template assembled from your wording. Revise it for accuracy, scope and readability.")
        else:
            st.info("Add your topic and approach to create a starting title.")
        if topic and beneficiary and outcome:
            st.markdown("**A starting impact statement**")
            st.write(f"This project explores {topic} for {beneficiary}. It aims to produce findings that could support {outcome}. The proposal should explain the baseline, measurable outcome and route from findings to practical use.")
        if context['theme'] != "Not selected yet":
            st.markdown("**Check the connection**")
            st.write("Explain the actual contribution, identify a relevant group or advisor, and check the fit with them. A theme selection or a more attractive title does not establish impact or strategic alignment.")
        st.link_button("Explore JCU's research priorities", "https://www.jcu.edu.au/research", width="stretch")
        st.link_button("Find researchers and potential collaborators", "https://portfolio.jcu.edu.au/", width="stretch")
        example = EXAMPLES.get(context['discipline'],EXAMPLES['Engineering and technology'])
        with st.expander("An illustrative before-and-after"):
            st.write(f"Broad topic: {example[0]}")
            st.write(f"More focused starting title: {example[1]}")
            st.caption(example[2])
            st.caption("Illustrative wording, not an endorsed project or a verified match to JCU priorities.")

with method_tab:
    st.subheader("A transparent estimate, with room for uncertainty")
    st.write("The four category weights follow JCU's published assessment framework. All selections are self-reported. The app has not reviewed your transcript, research outputs, project or advisors.")
    st.table({"Area":[a.title for a in AREAS], "Published maximum":[a.maximum for a in AREAS]})
    st.markdown("**How this planner turns selections into a range**")
    st.markdown("""
1. Answer levels run from 0 to 4. Internal question weights combine the answers in each area.
2. An unanswered item can span its full range. It stays grey until some preparation in that area is described.
3. A selected level has an app-defined ±10-percentage-point sensitivity margin, bounded by 0–100%. This is **not a statistical confidence interval**.
4. A neutral class-rank or award selection is removed from that area's internal calculation.
5. The academic area uses **conservative app-only ceilings** of 37, 42 or 50 points, inspired by the rubric's academic bands. These are planning assumptions, not binding JCU rules. Unknown answers do not impose a low ceiling.
6. The four area ranges are added, then rounded outward to whole numbers. There is no predicted funding threshold or probability of success.
""")
    with st.expander("See the academic planning ceilings"):
        st.table({"Self-reported profile element":["Recent grades ≤74% or research pathway not yet established", "Recent grades 75–84% or Honours IIA/comparable preparation", "Recent grades ≥85% and outstanding research qualification/preparation"], "App planning ceiling":["37 / 50", "42 / 50", "50 / 50"]})
        st.caption("Where two known answers imply different ceilings, the lower one is used. A ceiling never sets a minimum score. A low score is not an admission refusal; a high score does not establish eligibility.")
    with st.expander("See every internal question weight"):
        st.table({"Area":[AREA_BY_ID[q.area].short for q in QUESTIONS], "Question":[q.label for q in QUESTIONS], "Internal weight (app assumption)":[q.weight for q in QUESTIONS]})
        st.caption("Internal weights sum to 100 within each area before optional neutral answers are excluded. Only the four outer maxima are JCU's published weights.")
    st.markdown("**Useful boundaries**")
    st.write("The current rubric considers research-output quality without a fixed points-per-paper schedule. There is no automatic journal-count bonus in this app. The published GPA descriptions are ≥85%, 75–84% and ≤74%; the app does not introduce an 80% eligibility cutoff. First-class honours and ranking first in a cohort are different concepts.")
    st.write("Actual outcomes depend on JCU's assessment, qualification equivalence, relative opportunity, the applicant pool, available funding and any priority or strategic allocation. Overseas applicants should ask GRS about grade equivalence. Always check current admission requirements and scholarship dates on JCU's website.")
    st.caption(f"Sources checked {CHECKED_ON}. This app does not automatically update its model when university policies change.")
    for name,url in SOURCES:
        st.markdown(f"- [{name}]({url})")
    st.markdown("**Questions for GRS or your prospective advisor**")
    st.write("Which qualification and recent grades will be assessed? Is my research training sufficient? What should I strengthen before applying? Are research costs covered? Which scholarship route and current round are appropriate?")
    st.markdown("Contact: [grs@jcu.edu.au](mailto:grs@jcu.edu.au)")

st.divider()
st.caption("A guide for reflection and discussion. Independent of James Cook University. No scholarship outcome is implied.")

