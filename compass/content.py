"""Question bank and original coaching prompts. Edit here to customise the app."""

from dataclasses import dataclass

CHECKED_ON = "9 December 2026"
MODEL_VERSION = "1.0"
DISCLAIMER = (
    "Independent planning tool, informed by JCU's published framework. "
    "Suggestions and estimates only; this is not a JCU assessment, proof of eligibility, "
    "an application ranking or a probability of receiving a scholarship."
)

SOURCES = [
    ("JCU scholarship scoring procedure", "https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure"),
    ("JCU detailed assessment rubric", "https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf"),
    ("JCU assessment framework (Appendix 1)", "https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure/Appendix-1-HDR-Scholarship-Applicant-Assessment-Framework.pdf"),
    ("JCU Primary Advisor Statement", "https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/primary-advisor-statement"),
    ("International HDR scholarships", "https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates"),
    ("JCU research themes and priorities", "https://www.jcu.edu.au/research"),
    ("Find JCU researchers", "https://portfolio.jcu.edu.au/"),
]

THEMES = [
    "Not selected yet",
    "Advancing Health and Well-being in the Tropics",
    "Thriving Tropical Marine & Terrestrial Ecosystems & Environments",
    "Sustainable & Resilient Regional & Tropical Economies",
    "Enriching People, Communities & Societies of the Tropics",
    "Elevating & Supporting Indigenous Futures",
    "Another College or Institute priority — discuss with your advisor",
]

DISCIPLINES = ["Not selected yet", "Engineering and technology", "Health and medicine", "Environment and marine science", "Business and social sciences", "Education and humanities", "Another field"]

@dataclass(frozen=True)
class Option:
    code: str
    label: str
    level: float | None
    neutral: bool = False

UNKNOWN = Option("unknown", "Choose an option / not sure yet", None)
NA = Option("na", "Not available or not applicable — leave neutral", None, True)

def levels(*labels: str, optional: bool = False) -> tuple[Option, ...]:
    items = (UNKNOWN,) + tuple(Option(str(i), label, float(i)) for i, label in enumerate(labels))
    return items + ((NA,) if optional else ())

@dataclass(frozen=True)
class Question:
    id: str
    area: str
    label: str
    help: str
    weight: float
    options: tuple[Option, ...]
    action: str
    prepare: str
    timing: str = "Next 2–6 weeks"

@dataclass(frozen=True)
class Area:
    id: str
    short: str
    title: str
    maximum: int
    intro: str

AREAS = (
    Area("academic", "Academics", "Academic performance", 50, "Build a clear picture of your qualifications, recent results and research work."),
    Area("skills", "Research skills", "Experience and research skills", 20, "Show how you think, investigate and communicate—not simply how many activities you have attended."),
    Area("project", "Project", "Research project", 15, "Turn an interesting topic into a focused, useful and feasible project."),
    Area("team", "Advisory team", "Advisory team and environment", 15, "Identify the people, support and resources that can help the project succeed."),
)

QUESTIONS = (
    Question("qualification", "academic", "How clear is your research qualification pathway?", "Choose the closest description. Only JCU can confirm overseas equivalence and admission eligibility.", 18,
        levels("No research qualification or pathway identified", "Bachelor's study with little supervised research", "Some supervised research; equivalence needs review", "Honours IIA or comparable research preparation", "Honours I, research master's, or comparable outstanding preparation"),
        "Check JCU's published PhD entry and research-training pathways. If you need more preparation, explore a suitable research-methods qualification or research master's pathway before enrolling in extra study.",
        "A short summary of supervised research, thesis duration and qualification results.", "Discuss before applying"),
    Question("grades", "academic", "Which recent academic performance band fits your record?", "Use an assessed percentage equivalent where available. Do not divide a foreign GPA by its maximum. JCU's rubric particularly considers the most recent two full-time-equivalent years.", 30,
        (UNKNOWN, Option("low", "74% or below — assessed or suitable percentage scale", 2), Option("strong", "75–84% — assessed or suitable percentage scale", 3), Option("outstanding", "85% or above — assessed or suitable percentage scale", 4)),
        "Check the JCU website for current academic and overseas-qualification information. If grades are a weakness, consider whether strong recent research study is a sensible pathway; an additional qualification is not a guaranteed scholarship solution.",
        "Transcript, grading legend and separate recent-study and thesis results.", "Discuss before applying"),
    Question("thesis", "academic", "How developed is your thesis or substantial research project?", "Consider originality, method, checking of results and ability to explain limitations.", 24,
        levels("No substantial research project yet", "A proposal or early project is underway", "A completed project with basic analysis", "A strong project with sound checking and discussion", "A rigorous project with clear originality and independent evaluation"),
        "Review the thesis with a researcher. Identify the main unanswered question, strengthen validation or analysis, and explain what the results can and cannot show.",
        "A two-page research summary, key findings and one example of validation or critical evaluation."),
    Question("outputs", "academic", "What is the quality of your best research output?", "A rigorous thesis or technical report can be a strong output. A journal paper is not compulsory, and paper counts do not automatically add points.", 20,
        levels("No research output to discuss yet", "Early draft with substantial work remaining", "A complete output needing stronger analysis or revision", "A strong thesis, report or manuscript with a clear contribution", "A rigorous, independently reviewed thesis, report or accepted paper; my contribution is clear"),
        "Collaborate with researchers whose methods or expertise complement yours. Develop one sound research question into a rigorous thesis, report or journal paper. Improve analysis and validation before increasing the number of papers.",
        "Your strongest output and a short description of your own intellectual and practical contribution."),
    Question("standing", "academic", "Can your class standing be put into context?", "First-class honours is a grade classification, not the same as ranking first. If your institution does not issue ranks, choose the neutral option.", 5,
        levels("A ranking exists but I have not checked it", "Some informal information about standing", "Official standing is available", "Official standing shows a high position in the cohort", "Official standing shows an exceptional position in the cohort", optional=True),
        "If your institution issues class ranks, request a letter giving your position, cohort size and the period covered. Otherwise use the neutral option and discuss your results in their grading context.",
        "An institutional rank letter, if available. Do not invent a rank from GPA."),
    Question("recognition", "academic", "Do you have relevant academic prizes or recognition?", "Awards are supporting context. Having no applicable award can be left neutral in this planner.", 3,
        levels("I have not checked available academic recognition", "Relevant recognition is informal", "One relevant academic achievement can be described", "Competitive recognition supports my academic record", "Exceptional competitive recognition supports my record", optional=True),
        "Check whether existing academic prizes, competitive awards or research achievements are relevant. Describe their selection basis; do not spend time collecting unrelated certificates.",
        "A concise award description and its selection criteria, if relevant."),
    Question("thinking", "skills", "Can you explain why your research approach is sound?", "Think about a decision you made, alternatives you rejected and a limitation you identified.", 30,
        levels("No example yet", "I can summarise other people's methods", "I can justify some choices in my own work", "I can compare alternatives and defend my decisions", "I can independently challenge assumptions and evaluate limitations"),
        "Choose a result from your work. Write why you trust it, what alternative explanation is possible, and what additional check would distinguish the two.",
        "A one-page critical discussion of a finding or methodological decision."),
    Question("writing", "skills", "How ready is your research writing?", "Judge a substantial piece of your own writing, rather than only an English test result.", 30,
        levels("No substantial writing sample", "A draft needs major structural help", "A readable draft needs stronger argument or editing", "A clear, well-supported research argument", "An independently produced, polished and persuasive research argument"),
        "Ask an experienced researcher to review a short writing sample. Revise its central argument, paragraph structure, use of sources and explanation of uncertainty.",
        "A polished abstract and two or three pages of your strongest research writing."),
    Question("experience", "skills", "What research experience do you have beyond assessed study?", "Include substantive industry, assistant, volunteer or professional research. Describe responsibilities and learning, not just duration.", 25,
        levels("No additional research experience yet", "Observation or occasional assistance", "A defined research task with supervision", "Substantial responsibility for a research task", "Independent, sustained contribution to a research project"),
        "Approach a research group about a defined, manageable contribution such as data analysis, experiments, modelling or a careful evidence review. Agree responsibilities, mentoring and authorship expectations early.",
        "A short account of your contribution, methods used and what you learned.", "Next 1–3 months"),
    Question("methods", "skills", "How prepared are you to use the methods your project needs?", "This additional coaching question supports discussion of research readiness; it is not a separate official JCU criterion.", 15,
        levels("Required methods are not identified", "I know which methods I need to learn", "I have used some methods with help", "I can apply the main methods and check their quality", "I can adapt, validate and explain the methods independently"),
        "List the two methods most important to your project. Complete one small reproducible exercise and ask someone experienced to review it.",
        "A small analysis, code notebook, worked example or methods note."),
    Question("question", "project", "How focused is the research question?", "A persuasive title follows a clear problem, gap, question and feasible approach.", 20,
        levels("Only a broad topic", "A topic and possible question", "A question and initial research gap", "A focused question supported by a realistic approach", "A well-justified question with feasible methods and clear contribution"),
        "Replace the broad topic with one answerable question. State the knowledge gap, what you will compare or test, and what a useful result would change.",
        "A one-page concept note with the problem, question, approach and expected contribution."),
    Question("alignment", "project", "How specific is the link to JCU or College research priorities?", "Selecting a theme or adding tropical keywords does not establish strategic fit. Discuss the actual research contribution with an advisor.", 25,
        levels("No connection explored yet", "A broad theme seems relevant", "A plausible connection is described", "A specific priority and research group fit are explained", "Specific strategic fit has been discussed with the proposed team"),
        "Read JCU and College research priorities, then identify a genuine connection. Explain which problem your project addresses and how your proposed research group is positioned to help; do not just change the title.",
        "A short alignment paragraph tied to a named priority and proposed research group."),
    Question("impact", "project", "Who could use the results, and how?", "Potential impact can be societal, environmental, cultural, scientific, clinical or industrial.", 25,
        levels("Beneficiaries are not identified", "A general benefit is suggested", "Users and a plausible benefit are identified", "A route from findings to useful outcomes is described", "An achievable impact pathway has been discussed with relevant users"),
        "Identify one group who could use the findings. Ask what decision they need to make, choose a measurable outcome, and describe how results could reach them.",
        "An impact paragraph: user, problem, useful outcome and route to adoption."),
    Question("internship", "project", "Is there a realistic internship or external engagement opportunity?", "An idea is different from an agreed opportunity. Check practical suitability with the advisor.", 10,
        levels("Not explored yet", "Open to considering an internship", "A suitable external organisation is identified", "An appropriate opportunity has been discussed", "A suitable opportunity and practical arrangements are identified"),
        "Discuss a relevant industry, government, community or research placement with your advisor. Identify a possible host, a useful task and how it fits the research timetable.",
        "A brief host and task outline, with the status of any discussion."),
    Question("funding", "project", "How clear is funding for the research itself?", "Project costs are separate from your living stipend. An anticipated grant is not secured funding.", 20,
        levels("Research costs and funding are unknown", "Likely costs have been roughly identified", "A budget and possible funding sources are outlined", "Most resources are available; a funding gap remains", "Necessary research costs are covered and confirmed by the team"),
        "Prepare a simple budget covering experiments, data, software, travel and consumables. Ask the proposed advisor which costs are already covered and which need funding.",
        "A project budget and a clear distinction between confirmed and proposed support.", "Discuss before applying"),
    Question("supervision", "team", "How clear is the primary advisor's support and supervision experience?", "Discuss the person's capacity, mentoring and research-student support, relative to career stage.", 20,
        levels("No potential advisor identified", "A potential advisor has been identified", "Initial contact made; capacity and support need discussion", "Relevant supervision experience and willingness have been discussed", "Availability, support and relevant student outcomes have been discussed in detail"),
        "Arrange a discussion with a prospective advisor about availability, expectations and how they support research students. Ask how the proposed arrangement fits your needs.",
        "A proposed supervision arrangement and agreed next steps.", "Discuss before applying"),
    Question("expertise", "team", "Does the advisory team cover the expertise the project needs?", "A complementary team is more useful than a list of well-known names.", 20,
        levels("The necessary expertise is unknown", "One relevant advisor is identified", "Some expertise is covered; important gaps remain", "The proposed team covers most required expertise", "The team covers the required expertise with clear complementary roles"),
        "Map each key method and topic to a proposed advisor. Discuss a co-advisor or collaborator for any important gap.",
        "A simple methods-to-advisor map."),
    Question("mentoring", "team", "Is there a practical mentoring and development plan?", "Consider meeting frequency, feedback, milestones, training and career development.", 20,
        levels("No support plan yet", "General willingness to support is expressed", "Some meeting and training arrangements are proposed", "A clear supervision and development plan is outlined", "A realistic plan covers meetings, feedback, milestones and development"),
        "Agree a draft plan for meetings, feedback turnaround, research training, milestones and career development. Revisit it when the project scope changes.",
        "A short mentoring plan that you and your proposed advisors can discuss."),
    Question("team_research", "team", "How relevant is the team's research activity to this project?", "Consider relevant work and external support in the discipline; avoid using journal counts alone.", 20,
        levels("I have not explored the team's work", "Broadly related work is visible", "Some relevant outputs or projects are identified", "Relevant research activity and support are clear", "The team's current expertise, outputs and support closely fit the project"),
        "Read a small set of the team's recent work. Discuss how the proposed project builds on their expertise and which current collaborations or support are relevant.",
        "A short explanation of team–project fit with a few relevant examples."),
    Question("resources", "team", "Will the research environment provide the resources you need?", "Think about data access, facilities, computing, software, equipment and practical training.", 15,
        levels("Resources are not identified", "A list of requirements is forming", "Some access is available; major gaps remain", "Most resources are available; arrangements need confirming", "Required resources, access and support have been discussed and confirmed"),
        "List the resources needed for the first year. Ask the team to confirm access, support and any restrictions before you rely on them in the proposal.",
        "A first-year resource checklist and unresolved access questions."),
    Question("ecr", "team", "Has the team considered early career researcher development?", "Where appropriate, discuss how an early career advisor will be supported by experienced colleagues.", 5,
        levels("Not discussed yet", "An early career researcher might be involved", "A possible role has been identified", "An appropriate role and experienced support are proposed", "A clear role, mentoring and support arrangement is in place"),
        "Ask the team whether an early career advisor would add useful expertise, and how experienced colleagues would support their development and your supervision.",
        "A clear role and support arrangement, if appropriate."),
)

QUESTION_BY_ID = {q.id: q for q in QUESTIONS}
AREA_BY_ID = {a.id: a for a in AREAS}

EXAMPLES = {
    "Engineering and technology": (
        "Battery cooling", "CFD and experimental evaluation of battery cooling for reliable energy storage in hot tropical conditions",
        "Define the temperature range, comparison case and reliability measure; verify that the setting is relevant to your actual project.",
    ),
    "Health and medicine": (
        "Diabetes care", "Evaluating a practical approach to improving diabetes follow-up in regional and remote communities",
        "Specify the care setting, outcome and implementation barriers; discuss feasible access and study design.",
    ),
    "Environment and marine science": (
        "Water quality", "Testing an early-warning approach to water-quality risks in tropical coastal catchments",
        "Identify the decision maker, baseline method and validation data.",
    ),
    "Business and social sciences": (
        "Regional business resilience", "Understanding barriers to low-carbon transitions for regional businesses in northern Australia",
        "Specify the sector, research question and practical decision the findings could inform.",
    ),
    "Education and humanities": (
        "Student participation", "Evaluating strategies to improve participation in regional higher education",
        "Specify whose participation, what barrier and how an improvement could be assessed.",
    ),
}
