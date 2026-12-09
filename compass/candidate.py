"""The supervisor's enquiry preferences and a separate scholarship planner."""

from dataclasses import dataclass
from copy import deepcopy
from math import floor, ceil, isfinite
from urllib.parse import urlencode
import json

NAME = "Dr Mehdi Khatamifar"
EMAIL = "mehdi.khatamifar2@jcu.edu.au"
PROFILE = "https://portfolio.jcu.edu.au/researchers/mehdi.khatamifar2"
REVIEW_DATE = "9 December 2026"
MIN_PAPERS = 2
PREFERRED_PAPERS = 3
GPA_TARGET = 85  # Strictly above 85%, as requested by the supervisor.
PALETTE = {"orange":"#F5542E", "yellow":"#F2C327", "green":"#008B6E", "cyan":"#00AEDE", "blue":"#0067AD"}

TOPICS = (
    "Thermal management & energy", "Ventilation & industrial airflow",
    "AI, surrogate models & digital twins", "Structures & extreme loading",
    "Mining & defence engineering", "Agriculture & aquaculture engineering",
    "Still exploring my interests",
)
SOLVERS = ("ANSYS Fluent / CFX", "OpenFOAM", "STAR-CCM+", "COMSOL", "Another CFD solver")
CHOICES = {
    "degree": {"unknown":"Choose your research preparation", "honours":"Honours with a substantial research thesis", "research_masters":"Research master's", "masters_thesis":"Coursework master's with a substantial research thesis", "bachelor_project":"Bachelor's degree with a research project", "other":"Other qualification / research training"},
    "cfd": {"unknown":"Choose your CFD experience", "none":"I have not used CFD yet", "intro":"I understand the basics / have followed tutorials", "project":"I have used CFD in a project", "independent":"I can build, validate and explain CFD models independently"},
    "coding": {"unknown":"Choose your coding experience", "none":"I have not coded yet", "basic":"I can write or adapt basic scripts", "project":"I have written code for a project", "independent":"I can develop and check research code independently"},
    "ai": {"unknown":"Choose your AI / ML familiarity", "none":"I am not familiar with these methods yet", "basic":"I understand the basic ideas and have explored examples", "project":"I have used ML / neural networks in a project", "independent":"I can develop and evaluate AI / ML models"},
    "gpa_basis": {"unknown":"Choose how your grades are reported", "percentage":"Percentage average / confirmed percentage equivalent", "other":"Another GPA scale — percentage equivalence needs review"},
    "english": {"unknown":"Choose your English proficiency status", "certificate":"I have a certificate that meets the current JCU requirement", "results":"I am waiting for test results", "preparing":"I am preparing / have booked a test", "none":"I do not have a certificate yet", "exempt":"JCU has confirmed an exemption for me"},
}

FIT_DEFAULT = {"interests":[], "degree":"unknown", "cfd":"unknown", "solvers":[], "coding":"unknown", "ai":"unknown", "gpa_basis":"unknown", "gpa_value":None, "papers":None, "english":"unknown"}
STEPS = ("Research fit", "Technical skills", "Qualifications")
CHECK_STEPS = {"interests":0, "degree":0, "cfd":1, "coding":1, "ai":1, "grades":2, "papers":2, "english":2}

@dataclass(frozen=True)
class FitCheck:
    id: str
    title: str
    strength: float | None
    detail: str
    suggestion: str

    @property
    def met(self):
        return self.strength == 1

    @property
    def status(self):
        return "Described" if self.met else "To explore" if self.strength is None else "Build next"

def fit_checks(fit):
    topics = [x for x in fit['interests'] if x != TOPICS[-1]]
    interest = 1.0 if topics else 0.0 if fit['interests'] else None
    degree = {"unknown":None, "honours":1.0, "research_masters":1.0, "masters_thesis":1.0, "bachelor_project":0.65, "other":0.35}[fit['degree']]
    cfd = {"unknown":None, "none":0.0, "intro":0.45, "project":1.0, "independent":1.0}[fit['cfd']]
    if cfd is not None and cfd > 0 and not fit['solvers']:
        cfd = min(cfd,0.45)
    coding = None if fit['coding']=='unknown' else 0.0 if fit['coding']=='none' else 1.0
    ai = None if fit['ai']=='unknown' else 0.0 if fit['ai']=='none' else 1.0
    grade = fit['gpa_value'] if fit['gpa_basis']=='percentage' else None
    grade_strength = None if grade is None else 1.0 if grade > GPA_TARGET else 0.6 if grade >= 75 else 0.25
    papers = fit['papers']
    paper_strength = None if papers is None else min(1.0,papers/MIN_PAPERS)
    english = {"unknown":None,"certificate":1.0,"results":0.5,"preparing":0.35,"none":0.0,"exempt":1.0}[fit['english']]
    return (
        FitCheck("interests","Research interests",interest,', '.join(topics) or 'Choose a research connection',"Read my current projects and publications, then describe one engineering problem you would like to investigate."),
        FitCheck("degree","Research preparation",degree,CHOICES['degree'][fit['degree']],"Summarise your degree, thesis and research training. Ask GRS to confirm the appropriate PhD pathway or overseas equivalence."),
        FitCheck("cfd","CFD & solver practice",cfd,CHOICES['cfd'][fit['cfd']],"Complete a small CFD project in ANSYS Fluent/CFX, OpenFOAM or another solver. Be ready to explain meshing, boundary conditions, convergence and validation."),
        FitCheck("coding","Coding",coding,CHOICES['coding'][fit['coding']],"Practise Python, MATLAB or a similar language by automating one research task, such as processing simulation data or plotting results."),
        FitCheck("ai","AI / ML foundations",ai,CHOICES['ai'][fit['ai']],"Build a small regression or neural-network example. Learn to separate training and test data and explain model error before combining AI with CFD."),
        FitCheck("grades","GPA above 85%",grade_strength, f"{grade:g}%" if grade is not None else 'Percentage equivalent needs confirmation' if fit['gpa_basis']=='other' else 'Add your academic result',"Provide your transcript and grading scale. Discuss the record honestly; do not convert an overseas GPA by dividing it by its maximum. Ask about suitable research preparation if your grades are below my preferred range."),
        FitCheck("papers","2–3 journal papers",paper_strength, 'Add your publication record' if papers is None else f"{papers} published journal paper{'s' if papers!=1 else ''}","Aim for at least two published journal papers; three is preferred. Collaborate on a genuine research contribution, strengthen validation and analysis, and explain your own role. Submitted manuscripts do not count as published papers."),
        FitCheck("english","English proficiency",english,CHOICES['english'][fit['english']],"Prepare a recognised English proficiency certificate that meets JCU's current requirements, or confirm any applicable exemption with JCU."),
    )

SCHOLARSHIP = {
    "academic": {"title":"Academic record", "short":"Academics", "maximum":50, "question":"How would you describe your academic and research record?", "help":"Consider recent grades, research qualification, thesis, class standing and output quality together. A publication count alone does not establish a band.", "options":{"unknown":("Choose a description",0,50), "developing":("Developing — academic or research gaps remain",0,37), "strong":("Strong — consistently good grades and research work",37.5,42), "outstanding":("Outstanding — exceptional grades and research work",42.5,50)}, "tips":("Ask how your recent grades and research qualification will be assessed.","Strengthen one rigorous thesis or journal paper with experienced collaborators.","Provide class standing or academic awards where available; explain your own contribution.")},
    "skills": {"title":"Research skills", "short":"Skills", "maximum":20, "question":"How clearly can you demonstrate independent research skills?", "help":"Use examples of critical thinking, writing and research work. CFD, coding and AI projects can provide useful examples.", "options":{"unknown":("Choose a description",0,20), "developing":("Developing — I need more practice and examples",0,10), "working":("Working foundation — I have relevant examples",10,14.5), "strong":("Strong — I can defend my decisions and communicate clearly",15,20)}, "tips":("Prepare a short CFD or coding example and explain how you checked it.","Revise a writing sample with feedback from an experienced researcher.","Join a research collaboration where you can make a defined, substantive contribution.")},
    "project": {"title":"Project & impact", "short":"Project", "maximum":15, "question":"How developed is the proposed project?", "help":"Think about a focused question, genuine JCU/College fit, beneficiaries, feasible methods, project costs and external engagement.", "options":{"unknown":("Choose a description",0,15), "developing":("Early idea — the question and impact need work",0,7), "working":("Taking shape — clear question and plausible benefit",7,11), "strong":("Strong — specific impact, strategic fit and resources",11.5,15)}, "tips":("Choose one useful engineering problem and a measurable outcome.","Explain the real link to JCU and College research priorities; a new title alone is insufficient.","Discuss who could use the results, research costs and a suitable external or internship opportunity.")},
    "team": {"title":"Team & support", "short":"Team", "maximum":15, "question":"How clear are the supervision and research support arrangements?", "help":"Consider complementary advisors, mentoring, relevant research experience and access to the resources your project needs.", "options":{"unknown":("Choose a description",0,15), "developing":("Early discussion — support arrangements are unclear",0,7), "working":("Taking shape — relevant advisors and resources identified",7,11), "strong":("Strong — complementary expertise and a clear support plan",11.5,15)}, "tips":("Discuss supervision capacity and a co-advisor for any expertise gap.","Agree how meetings, feedback, training and milestones could work.","Confirm access to computing, software, data or laboratories and consider early career advisor development.")},
}

def scholarship_result(selections):
    areas=[]
    for key, spec in SCHOLARSHIP.items():
        selected=selections.get(key,'unknown')
        _,low,high=spec['options'][selected]
        areas.append({'id':key,'title':spec['title'],'short':spec['short'],'maximum':spec['maximum'], 'low':low,'high':high,'answered':int(selected!='unknown'),'total':1,'strength':None if selected=='unknown' else (low+high)/(2*spec['maximum']), 'label':'Not explored' if selected=='unknown' else spec['options'][selected][0].split(' — ')[0]})
    return {'areas':areas,'low':floor(sum(a['low'] for a in areas)), 'high':ceil(sum(a['high'] for a in areas)), 'answered':sum(a['answered'] for a in areas),'total':4,'started':any(a['answered'] for a in areas)}

def new_candidate():
    return {'fit':deepcopy(FIT_DEFAULT),'scholarship':{key:'unknown' for key in SCHOLARSHIP},'project':{'topic':'','benefit':''}}

def email_draft(fit):
    checks=fit_checks(fit)
    lines=[f'Dear {NAME},','', 'I am interested in discussing a PhD under your supervision at JCU.','', 'Here is a brief summary of my preparation:']
    for check in checks:
        lines.append(f'- {check.title}: {check.detail}')
    if fit['solvers']:
        lines.append('- CFD software: '+', '.join(fit['solvers']))
    lines += ['', 'I would appreciate a discussion of my research interests and preparation, and the opportunity to arrange an online interview at a mutually convenient time.', '', 'I can provide my CV, academic transcripts, a short research interest statement, publication links, a CFD/project example and English proficiency evidence or confirmed exemption.', '', 'Kind regards,','[Your name]']
    return '\n'.join(lines)

def email_url(fit):
    return f'mailto:{EMAIL}?'+urlencode({'subject':'PhD enquiry — CFD, AI and engineering research','body':email_draft(fit)})

def save_candidate(state):
    return json.dumps({'schema_version':2,'candidate':state},ensure_ascii=False,indent=2)

def load_candidate(payload):
    if len(payload)>100_000:
        raise ValueError('Please choose an exported profile smaller than 100 KB.')
    try:
        raw=json.loads(payload)
    except (ValueError,UnicodeError):
        raise ValueError('This is not a readable profile JSON file.') from None
    if not isinstance(raw,dict) or type(raw.get('schema_version')) is not int or raw['schema_version']!=2:
        raise ValueError('Choose a profile saved by this two-stage version of the app.')
    state=raw.get('candidate')
    if not isinstance(state,dict) or set(state)!={'fit','scholarship','project'}:
        raise ValueError('The profile has an unsupported format.')
    f,s,p=state['fit'],state['scholarship'],state['project']
    if not all(isinstance(x,dict) for x in (f,s,p)) or set(f)!=set(FIT_DEFAULT) or set(s)!=set(SCHOLARSHIP) or set(p)!={'topic','benefit'}:
        raise ValueError('The profile contains unexpected fields.')
    for key,options in CHOICES.items():
        if not isinstance(f[key],str) or f[key] not in options:
            raise ValueError('The profile contains an unsupported selection.')
    for key,options in [('interests',TOPICS),('solvers',SOLVERS)]:
        if not isinstance(f[key],list) or any(not isinstance(v,str) or v not in options for v in f[key]) or len(f[key])!=len(set(f[key])):
            raise ValueError('The profile contains an unsupported interest or solver.')
    if TOPICS[-1] in f['interests'] and len(f['interests'])>1:
        raise ValueError('Choose specific interests or the exploring option, rather than both.')
    for key,maximum in [('gpa_value',100),('papers',999)]:
        v=f[key]
        if v is not None and (type(v) not in (int,float) or not isfinite(v) or not 0<=v<=maximum or (key=='papers' and type(v) is not int)):
            raise ValueError('The profile contains an invalid grade or publication count.')
    if any(not isinstance(v,str) or v not in SCHOLARSHIP[k]['options'] for k,v in s.items()) or any(not isinstance(v,str) or len(v)>600 for v in p.values()):
        raise ValueError('The profile contains invalid scholarship or project details.')
    return deepcopy(state)
