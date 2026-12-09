"""A simple two-stage PhD enquiry and scholarship planner."""
from pathlib import Path
import streamlit as st

from compass.candidate import (
    NAME, EMAIL, PROFILE, REVIEW_DATE, TOPICS, SOLVERS, CHOICES, STEPS,
    CHECK_STEPS, SCHOLARSHIP, new_candidate, fit_checks, scholarship_result,
    email_draft, email_url, save_candidate, load_candidate,
)

ASSETS = Path(__file__).parent / 'compass'
st.set_page_config(page_title='PhD with Dr Mehdi Khatamifar',page_icon='🧑‍🔬',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>'+ (ASSETS/'style.css').read_text()+'</style>',unsafe_allow_html=True)
st.session_state.setdefault('candidate',new_candidate())
st.session_state.setdefault('fit_step',0)
st.session_state.setdefault('scholar_area','academic')

def save_fit(name):
    value=st.session_state['candidate_fit_'+name]
    if name=='interests' and TOPICS[-1] in value and len(value)>1:
        value=[TOPICS[-1]] if value[-1]==TOPICS[-1] else [v for v in value if v!=TOPICS[-1]]
        st.session_state['candidate_fit_'+name]=value
    st.session_state.candidate['fit'][name]=value

def choose_step(step):
    st.session_state.fit_step=step

def fit_ring_change():
    selected=st.session_state.get('fit_ring',{}).get('area')
    if selected in CHECK_STEPS:
        choose_step(CHECK_STEPS[selected])

def scholar_ring_change():
    selected=st.session_state.get('scholar_ring',{}).get('area')
    if selected in SCHOLARSHIP:
        st.session_state.scholar_area=selected

def save_scholarship(area):
    st.session_state.candidate['scholarship'][area]=st.session_state['candidate_scholar_'+area]

def save_project(name):
    st.session_state.candidate['project'][name]=st.session_state['candidate_project_'+name]

def fit_select(name,label,help=None):
    key='candidate_fit_'+name
    st.session_state.setdefault(key,st.session_state.candidate['fit'][name])
    return st.selectbox(label,list(CHOICES[name]),format_func=CHOICES[name].get,key=key,on_change=save_fit,args=(name,),help=help)

def fit_multi(name,label,options,help=None):
    key='candidate_fit_'+name
    st.session_state.setdefault(key,list(st.session_state.candidate['fit'][name]))
    return st.multiselect(label,options,key=key,on_change=save_fit,args=(name,),help=help,placeholder='Choose what applies to you')

def fit_number(name,label,maximum,integer=False):
    key='candidate_fit_'+name
    value=st.session_state.candidate['fit'][name]
    st.session_state.setdefault(key,int(value) if value is not None and integer else float(value) if value is not None else None)
    return st.number_input(label,min_value=0 if integer else 0.0,max_value=maximum if integer else float(maximum),value=None,step=1 if integer else 0.1,key=key,on_change=save_fit,args=(name,),placeholder='Enter a number')

def apply_state(state):
    for key in list(st.session_state):
        if key.startswith('candidate_') or key in ('fit_ring','scholar_ring'):
            del st.session_state[key]
    st.session_state.candidate=state
    st.session_state.fit_step=0
    st.session_state.scholar_area='academic'

def reset():
    apply_state(new_candidate())

def restore():
    uploaded=st.session_state.get('saved_profile')
    if uploaded is None:
        st.session_state.restore_message='Choose a saved profile first.'
        return
    try:
        apply_state(load_candidate(uploaded.getvalue()))
        st.session_state.restore_message='Your progress has been restored.'
    except ValueError as exc:
        st.session_state.restore_message=str(exc)

ring=st.components.v2.component('khatamifar_candidate_ring',html='<div id="compass-ring"></div>',css=(ASSETS/'ring.css').read_text(),js=(ASSETS/'ring.js').read_text())

st.markdown('''<div class="hero"><div class="hero-copy"><div class="eyebrow">JAMES COOK UNIVERSITY · PHD OPPORTUNITIES</div><h1>Research with<br>Dr Mehdi Khatamifar</h1><p>Bring CFD, coding and AI together to solve useful engineering problems.</p><div class="hero-chips"><span>Explore your fit</span><span>Plan your next step</span><span>Start a conversation</span></div></div><div class="orbit" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><div>Ideas<br>into impact.</div></div></div>''',unsafe_allow_html=True)

fit_tab, scholarship_tab=st.tabs(['1 · PhD with me','2 · Scholarship preparation'])
fit=st.session_state.candidate['fit']
checks=fit_checks(fit)
met=sum(c.met for c in checks)

with fit_tab:
    st.markdown('<div class="section-label">FIRST, LET’S EXPLORE YOUR FIT</div>',unsafe_allow_html=True)
    st.write('I am looking for motivated researchers with hands-on CFD experience, some coding and familiarity with AI or machine learning.')
    st.markdown('<div class="target-strip"><span><b>CFD</b> + a solver</span><span><b>Coding</b> + AI / ML</span><span><b>GPA &gt;85%</b></span><span><b>2–3</b> journal papers</span><span><b>English</b> proficiency</span></div>',unsafe_allow_html=True)
    st.caption('These are my preferences for an initial PhD discussion. JCU confirms formal admission, qualification equivalence and scholarship decisions.')
    left,right=st.columns([1.35,0.9],gap='large')
    with left:
        st.radio('A quick check, one step at a time',list(range(3)),format_func=lambda i:f'{i+1}. {STEPS[i]}',key='fit_step',horizontal=True,label_visibility='collapsed')
        step=st.session_state.fit_step
        with st.container(border=True):
            st.markdown(f'<div class="section-label">STEP {step+1} / 3</div>',unsafe_allow_html=True)
            st.subheader(STEPS[step])
            if step==0:
                st.caption('Choose a connection to my research and tell me about your research preparation.')
                fit_multi('interests','What would you like to work on?',TOPICS)
                fit_select('degree','Your qualification and research background',help='Research training matters. This self-check cannot determine qualification equivalence or admission eligibility.')
                st.markdown(f'[Explore my research and publications ↗]({PROFILE})')
            elif step==1:
                fit_select('cfd','Your experience with CFD')
                fit_multi('solvers','CFD software you have used',SOLVERS,help='Include a solver you have actually used. Examples include ANSYS Fluent/CFX and OpenFOAM.')
                fit_select('coding','Coding')
                fit_select('ai','AI / ML / neural networks')
                st.caption('A small project you can explain is useful: what you modelled, how you checked it and what you learned.')
            else:
                fit_select('gpa_basis','How are your grades reported?')
                if fit['gpa_basis']=='percentage':
                    fit_number('gpa_value','Your percentage average / confirmed equivalent',100)
                    st.caption('My preferred profile is above 85%. A result of exactly 85% is below this personal target; it does not mean you are ineligible for JCU.')
                elif fit['gpa_basis']=='other':
                    st.info('Include your transcript and grading scale in your enquiry. Ask GRS to confirm equivalence; do not divide your GPA by its maximum.')
                fit_number('papers','Published peer-reviewed journal papers',999,integer=True)
                st.caption('Two is the minimum target for this enquiry profile; three or more is preferred. Count published papers, not submissions or manuscripts under review.')
                fit_select('english','English proficiency certificate',help='JCU must confirm the current test requirements, certificate validity or an applicable exemption.')
            st.write('')
            back,next_col=st.columns(2)
            back.button('← Back',disabled=step==0,on_click=choose_step,args=(max(0,step-1),),width='stretch')
            next_col.button('Next →',disabled=step==2,on_click=choose_step,args=(min(2,step+1),),type='primary',width='stretch')
    with right:
        ring(key='fit_ring',data={
            'mode':'fit','active':next((c.id for c in checks if CHECK_STEPS[c.id]==st.session_state.fit_step),'interests'),
            'heading':'YOUR RESEARCH FIT','answered':sum(c.strength is not None for c in checks),'total':8,
            'started':any(c.strength is not None for c in checks),'low':0,'high':0,
            'centreLabel':'PREFERENCES DESCRIBED','centreValue':f'{met} / 8','centreDetail':'a starting point for discussion',
            'areas':[{'id':c.id,'title':c.title,'short':c.title,'maximum':12.5,'strength':c.strength,'answered':int(c.strength is not None),'total':1,'label':c.status} for c in checks]},on_area_change=fit_ring_change)
        if met==8:
            st.success('Your selections describe my preferred starting profile. Email me to discuss the research fit and an online interview.')
        elif any(c.strength is not None for c in checks):
            st.caption('Keep building your profile. Green shows a preference you have described; orange or yellow suggests a next step. Grey means it still needs exploring.')
        else:
            st.caption('Your ring updates as you answer. Tap an area to jump to its questions.')
    current_checks=[c for c in checks if CHECK_STEPS[c.id]==step and not c.met]
    if current_checks and any(c.strength is not None for c in current_checks):
        with st.expander('What could I strengthen next?'):
            for check in current_checks:
                st.markdown(f'**{check.title}** — {check.suggestion}')
    with st.container(border=True):
        contact,button_col=st.columns([1.65,1],gap='large')
        with contact:
            st.markdown('<div class="section-label">LET’S TALK ABOUT YOUR IDEAS</div>',unsafe_allow_html=True)
            st.subheader('Start with a short email')
            st.write('Tell me what you would like to research and where your experience fits. We can discuss your preparation and arrange an online interview.')
            st.markdown(f'[{EMAIL}](mailto:{EMAIL})')
        with button_col:
            st.link_button('Prepare my PhD enquiry ↗',email_url(fit),type='primary',width='stretch')
            st.caption('Opens your email app with an editable draft. Add your CV, transcript, research interests, paper links and English evidence or confirmed exemption. No email is sent by this app.')
        with st.expander('View or copy the email draft'):
            st.code(email_draft(fit),language=None,wrap_lines=True)
            st.download_button('Download email draft',email_draft(fit),'phd_enquiry_draft.txt','text/plain')

with scholarship_tab:
    st.markdown('<div class="section-label">SECOND, PLAN THE FUNDING APPLICATION</div>',unsafe_allow_html=True)
    st.subheader('Scholarship preparation')
    st.write('Once we have discussed the project and supervision fit, explore the four areas used in the JCU scholarship framework.')
    st.caption('You can explore this stage at any time. The range is an informal self-assessment; it is not a JCU mark, rank or funding prediction.')
    selections=st.session_state.candidate['scholarship']
    score=scholarship_result(selections)
    sl,sr=st.columns([0.9,1.35],gap='large')
    with sl:
        ring(key='scholar_ring',data={'mode':'scholarship','active':st.session_state.scholar_area,'heading':'YOUR SCHOLARSHIP COMPASS',**score},on_area_change=scholar_ring_change)
        st.caption('Category weights: academic record 50, research skills 20, project 15 and team 15. Unexplored areas keep the range wide.')
    with sr:
        st.radio('Choose a scholarship area',list(SCHOLARSHIP),format_func=lambda k:SCHOLARSHIP[k]['short'],key='scholar_area',horizontal=True,label_visibility='collapsed')
        area=st.session_state.scholar_area
        spec=SCHOLARSHIP[area]
        with st.container(border=True):
            st.markdown(f'<div class="section-label">{spec["maximum"]} / 100 · PUBLISHED CATEGORY WEIGHT</div>',unsafe_allow_html=True)
            st.subheader(spec['title'])
            key='candidate_scholar_'+area
            st.session_state.setdefault(key,selections[area])
            st.selectbox(spec['question'],list(spec['options']),format_func=lambda k:spec['options'][k][0],key=key,on_change=save_scholarship,args=(area,))
            st.caption(spec['help'])
            st.markdown('**Three useful next moves**')
            for tip in spec['tips']:
                st.markdown('- '+tip)
    with st.expander('Shape an engineering project with impact'):
        st.caption('Make the connection real: a useful problem, a suitable method and a clear group who could use the result.')
        for name,label,placeholder in [('topic','The problem you want to study','For example: reliable battery cooling in hot conditions'),('benefit','Who could use the findings, and how?','For example: regional energy operators choosing safer cooling designs')]:
            key='candidate_project_'+name
            st.session_state.setdefault(key,st.session_state.candidate['project'][name])
            st.text_input(label,key=key,max_chars=600,placeholder=placeholder,on_change=save_project,args=(name,))
        project=st.session_state.candidate['project']
        if project['topic'] and project['benefit']:
            st.write(f"A starting concept to refine: investigate {project['topic']} and explain how the findings could help {project['benefit']}.")
        st.markdown('[Explore JCU research priorities ↗](https://www.jcu.edu.au/research)')
    with st.expander('How the estimate works · official information'):
        st.write('Four broad descriptions replace the longer questionnaire. Academic ranges follow the published rubric bands; the skills, project and team descriptions use simplified app-defined ranges. Unknown areas span 0 to the category maximum. We add the lower and upper endpoints and round outward. The result is not a statistical confidence interval.')
        st.write('Your CFD skills, GPA target and publication target in stage 1 are supervision preferences. They do not create an official JCU eligibility rule or fixed publication bonus in stage 2. Qualification equivalence, relative opportunity, project detail, the applicant pool, priority routes and available funding still need formal consideration.')
        st.markdown('[JCU scholarship rubric ↗](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf) · [Scholarship procedure ↗](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure) · [International scholarships ↗](https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates)')
        st.caption(f'Sources reviewed {REVIEW_DATE}. Always check the latest GRS requirements and dates.')

with st.expander('Save or reopen your progress'):
    st.caption('Your answers stay in this session. Download a profile to keep them; no documents or emails are submitted.')
    save_col,reset_col=st.columns(2)
    save_col.download_button('Save my progress',save_candidate(st.session_state.candidate),'khatamifar_phd_profile.json','application/json',width='stretch')
    reset_col.button('Start fresh',on_click=reset,width='stretch',help='Save your current progress first if you want to keep it.')
    st.file_uploader('Reopen a saved profile',type=['json'],key='saved_profile')
    st.button('Restore progress',on_click=restore)
    if 'restore_message' in st.session_state:
        st.info(st.session_state.restore_message)

st.markdown('<div class="footer"><span class="colour-dot orange"></span><span class="colour-dot yellow"></span><span class="colour-dot green"></span><span class="colour-dot cyan"></span><span class="colour-dot blue"></span><span>For an initial conversation. Supervision, admission and funding are confirmed through review.</span></div>',unsafe_allow_html=True)
