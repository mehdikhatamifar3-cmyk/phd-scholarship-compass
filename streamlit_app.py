"""Meet the supervisor, explore research fit, and prepare for a scholarship."""
from pathlib import Path
from html import escape
from base64 import b64encode
import streamlit as st

from compass.candidate import (
    NAME, EMAIL, PROFILE, REVIEW_DATE, TOPICS, SOLVERS, CHOICES, STEPS,
    CHECK_STEPS, SCHOLARSHIP, new_candidate, fit_checks, scholarship_result,
    email_draft, email_url, save_candidate, load_candidate,
)
from compass.content import QUESTIONS
from compass.engine import action_plan
from compass.supervisor import ROLE, UNIVERSITY, BIO, RESEARCH_THEMES, portrait_data_uri

ASSETS = Path(__file__).parent / 'compass'
st.set_page_config(page_title='PhD with Dr Mehdi Khatamifar',page_icon='🧑‍🔬',layout='wide',initial_sidebar_state='collapsed')
page_styles=(ASSETS/'style.css').read_text()
if st.session_state.get('selected_stage') is None:
    campus_photo=b64encode((ASSETS.parent/'static'/'jcu_campus.webp').read_bytes()).decode('ascii')
    page_styles+=':root{--campus-photo:url("data:image/webp;base64,'+campus_photo+'");}'
st.markdown('<style>'+page_styles+'</style>',unsafe_allow_html=True)
st.session_state.setdefault('candidate',new_candidate())
# Preserve stage 1 during a live update, without inventing detailed answers.
if set(st.session_state.candidate['scholarship'])==set(SCHOLARSHIP):
    st.session_state.candidate['scholarship']=new_candidate()['scholarship']
st.session_state.setdefault('fit_step',0)
st.session_state.setdefault('scholar_area','academic')
st.session_state.setdefault('selected_stage',None)

def open_journey():
    choice=st.session_state.get('journey_deck',{}).get('open')
    if choice in ('about','fit','scholarship'):
        st.session_state.selected_stage=choice
    elif choice=='home':
        st.session_state.selected_stage=None

def choose_journey(stage):
    st.session_state.selected_stage=stage

def ticket_divider():
    st.markdown('<div class="page-perforation" aria-hidden="true"></div>',unsafe_allow_html=True)

def save_fit(name):
    value=st.session_state['candidate_fit_'+name]
    if name=='interests' and TOPICS[-1] in value and len(value)>1:
        value=[TOPICS[-1]] if value[-1]==TOPICS[-1] else [v for v in value if v!=TOPICS[-1]]
        st.session_state['candidate_fit_'+name]=value
    st.session_state.candidate['fit'][name]=value

def choose_step(step):
    st.session_state.fit_step=step

def choose_scholarship_area(area):
    st.session_state.scholar_area=area

def fit_ring_change():
    selected=st.session_state.get('fit_ring',{}).get('area')
    if selected in CHECK_STEPS:
        choose_step(CHECK_STEPS[selected])

def fit_overview_change():
    selected=st.session_state.get('fit_overview_ring',{}).get('area')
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
        if key.startswith('candidate_') or key in ('fit_ring','fit_overview_ring','scholar_ring'):
            del st.session_state[key]
    st.session_state.candidate=state
    st.session_state.fit_step=0
    st.session_state.scholar_area='academic'

def reset():
    apply_state(new_candidate())
    st.session_state.selected_stage=None

def restore():
    uploaded=st.session_state.get('saved_profile')
    if uploaded is None:
        st.session_state.restore_message='Choose a saved profile first.'
        return
    try:
        apply_state(load_candidate(uploaded.getvalue()))
        st.session_state.selected_stage='fit'
        st.session_state.restore_message='Your progress has been restored.'
    except ValueError as exc:
        st.session_state.restore_message=str(exc)

ring=st.components.v2.component('khatamifar_candidate_ring',html='<div id="compass-ring"></div>',css=(ASSETS/'ring.css').read_text(),js=(ASSETS/'ring.js').read_text())

deck=st.components.v2.component('khatamifar_journey_deck',html='<div id="journey-deck-root"></div>',css=(ASSETS/'deck.css').read_text(),js=(ASSETS/'deck.js').read_text(),isolate_styles=False)

dropdown_readability=st.components.v2.component('khatamifar_dropdown_readability',html='<span id="dropdown-support" aria-hidden="true"></span>',js=(ASSETS/'dropdown.js').read_text())
with st.container(key='dropdown_support'):
    dropdown_readability(key='dropdown_readability')

navigation_class='site-nav landing-nav' if st.session_state.selected_stage is None else 'site-nav'
st.markdown(f'<nav class="{navigation_class}" aria-label="Main navigation"><span class="wordmark">MEHDI<span class="wordmark-dot"></span>JCU</span><a href="{PROFILE}" target="_blank" rel="noopener noreferrer">Research profile ↗</a></nav><h1 class="visually-hidden">PhD opportunities with {escape(NAME)}</h1>',unsafe_allow_html=True)

fit=st.session_state.candidate['fit']
checks=fit_checks(fit)
met=sum(c.met for c in checks)

selected_stage=st.session_state.selected_stage
preview=scholarship_result(st.session_state.candidate['scholarship'])
portrait=portrait_data_uri()
deck(key='journey_deck',data={'active':selected_stage,'portraitUrl':portrait,'role':ROLE,'university':UNIVERSITY,'fitStarted':any(c.strength is not None for c in checks),'fitMet':met,'scholarStarted':preview['started'],'low':preview['low'],'high':preview['high']},on_open_change=open_journey)

if selected_stage:
    with st.container(key=selected_stage+'_workspace'):
        if selected_stage=='about':
            photo_col,bio_col=st.columns([.65,1.75],gap='large')
            with photo_col:
                st.markdown(f'<figure class="supervisor-photo"><img src="{escape(portrait,quote=True)}" alt="{escape(NAME,quote=True)}" width="160" height="160"></figure>',unsafe_allow_html=True)
            with bio_col:
                st.subheader('Engineering research with practical impact')
                st.write(BIO)
                st.markdown('<div class="research-themes">'+''.join(f'<span>{escape(theme)}</span>' for theme in RESEARCH_THEMES)+'</div>',unsafe_allow_html=True)
                st.write('Explore my research and publications, then bring one problem you would like to investigate.')
            ticket_divider()
            profile_col,email_col=st.columns([1.5,1],gap='medium')
            profile_col.link_button('View my research & publications ↗',PROFILE,type='primary',width='stretch')
            with email_col, st.container(key='supervisor_email'):
                st.link_button('Email me ↗',f'mailto:{EMAIL}',width='stretch')
            st.caption('Include a brief research idea, your CV, academic record and examples of your work in an enquiry.')
            st.button('Explore my research fit →',key='continue_to_fit',on_click=choose_journey,args=('fit',),width='stretch')
        elif selected_stage=='fit':
            st.caption('These are my preferences for an initial PhD discussion. JCU confirms formal admission, qualification equivalence and scholarship decisions.')
            fit_ring_data={
                'mode':'fit','active':next((c.id for c in checks if CHECK_STEPS[c.id]==st.session_state.fit_step),'interests'),
                'heading':'YOUR RESEARCH FIT','answered':sum(c.strength is not None for c in checks),'total':8,
                'started':any(c.strength is not None for c in checks),'low':0,'high':0,
                'centreLabel':'PREFERENCES DESCRIBED','centreValue':f'{met} / 8','centreDetail':'a starting point for discussion',
                'areas':[{'id':c.id,'title':c.title,'short':'Published journal papers' if c.id=='papers' else c.title,'maximum':12.5,'strength':c.strength,'answered':int(c.strength is not None),'total':1,'label':c.status} for c in checks]}
            left,right=st.columns([1.35,0.9],gap='large')
            with left, st.container(key='fit_questions'):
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
                            st.info('Include your transcript and grading scale in your enquiry. Check the JCU website for qualification and grading information; do not divide your GPA by its maximum.')
                            st.markdown('[JCU entry and qualification information ↗](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications)')
                        fit_number('papers','Number of published journal papers',999,integer=True)
                        st.caption('Two is the minimum target for this enquiry profile; three or more is preferred. Count published papers, not submissions or manuscripts under review.')
                        fit_select('english','English proficiency certificate',help='JCU must confirm the current test requirements, certificate validity or an applicable exemption.')
                    st.write('')
                    back,next_col=st.columns(2)
                    back.button('← Back',disabled=step==0,on_click=choose_step,args=(max(0,step-1),),width='stretch')
                    next_col.button('Next →',disabled=step==2,on_click=choose_step,args=(min(2,step+1),),type='primary',width='stretch')
                current_checks=[c for c in checks if CHECK_STEPS[c.id]==step and not c.met]
                if current_checks and any(c.strength is not None for c in current_checks):
                    with st.expander('What could I strengthen next?'):
                        for check in current_checks:
                            st.markdown(f'**{check.title}** — {check.suggestion}')
            with right, st.container(key='fit_ring_dock'):
                ring(key='fit_ring',data={**fit_ring_data,'view':'dial'},on_area_change=fit_ring_change)
            with st.container(key='fit_overview'):
                st.markdown('<div class="section-label">YOUR PREPARATION AT A GLANCE</div>',unsafe_allow_html=True)
                ring(key='fit_overview_ring',data={**fit_ring_data,'view':'areas'},on_area_change=fit_overview_change)
            if met==8:
                st.success('Your selections describe my preferred starting profile. Email me to discuss the research fit and an online interview.')
            ticket_divider()
            with st.container(key='fit_contact'):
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

        elif selected_stage=='scholarship':
            st.caption('You can explore this stage at any time. The range is an informal self-assessment; it is not a JCU mark, rank or funding prediction.')
            selections=st.session_state.candidate['scholarship']
            score=scholarship_result(selections)
            suggestions=action_plan(selections,{})
            sl,sr=st.columns([0.9,1.35],gap='large')
            with sl, st.container(key='scholar_ring_dock'):
                ring(key='scholar_ring',data={'mode':'scholarship','active':st.session_state.scholar_area,'heading':'YOUR SCHOLARSHIP COMPASS',**score},on_area_change=scholar_ring_change)
                st.caption('Category weights: academic record 50, research skills 20, project 15 and team 15. Unexplored areas keep the range wide.')
            with sr:
                st.radio('Choose a scholarship area',list(SCHOLARSHIP),format_func=lambda k:SCHOLARSHIP[k]['short'],key='scholar_area',horizontal=True,label_visibility='collapsed')
                area=st.session_state.scholar_area
                spec=SCHOLARSHIP[area]
                area_index=list(SCHOLARSHIP).index(area)
                area_score=next(a for a in score['areas'] if a['id']==area)
                with st.container(border=True):
                    st.markdown(f'<div class="section-label">AREA {area_index+1} / 4 · {spec["maximum"]} / 100 WEIGHT</div>',unsafe_allow_html=True)
                    st.subheader(spec['title'])
                    st.caption(spec['intro'])
                    st.progress(area_score['answered']/area_score['total'],text=f"{area_score['answered']} of {area_score['total']} selections completed")
                    for question in QUESTIONS:
                        if question.area!=area:
                            continue
                        key='candidate_scholar_'+question.id
                        st.session_state.setdefault(key,selections[question.id])
                        labels={option.code:option.label for option in question.options}
                        st.selectbox(question.label,list(labels),format_func=labels.get,key=key,help=question.help,on_change=save_scholarship,args=(question.id,))
                    previous_area,next_area=st.columns(2)
                    previous_area.button('← Previous area',key='scholar_previous',disabled=area_index==0,on_click=choose_scholarship_area,args=(list(SCHOLARSHIP)[max(0,area_index-1)],),width='stretch')
                    next_area.button('Next area →',key='scholar_next',disabled=area_index==3,on_click=choose_scholarship_area,args=(list(SCHOLARSHIP)[min(3,area_index+1)],),width='stretch',type='primary')
                if area_score['strength'] is not None:
                    st.caption(f"Indicative area range: {area_score['low']:.0f}–{area_score['high']:.0f} / {spec['maximum']}. The ring updates as you select.")
                with st.expander('Suggested next steps for this area'):
                    relevant=[item for item in suggestions if item['area']==area]
                    if relevant:
                        for item in relevant[:3]:
                            st.markdown(f"**{item['title']}**")
                            st.write(item['action'])
                    else:
                        st.write('Your selections describe well-developed preparation in this area. Keep the supporting examples clear and specific.')
            ticket_divider()
            with st.expander('Shape an engineering project with impact'):
                st.caption('Make the connection real: a useful problem, a suitable method and a clear group who could use the result.')
                for name,label,placeholder in [('topic','The problem you want to study','For example: reliable battery cooling in hot conditions'),('benefit','Who could use the findings, and how?','For example: regional energy operators choosing safer cooling designs')]:
                    key='candidate_project_'+name
                    st.session_state.setdefault(key,st.session_state.candidate['project'][name])
                    st.text_input(label,key=key,max_chars=1000,placeholder=placeholder,on_change=save_project,args=(name,))
                project=st.session_state.candidate['project']
                if project['topic'] and project['benefit']:
                    st.write(f"A starting concept to refine: investigate {project['topic']} and explain how the findings could help {project['benefit']}.")
                st.markdown('[Explore JCU research priorities ↗](https://www.jcu.edu.au/research)')
            with st.expander('How the estimate works · official information'):
                st.write('Choose from the detailed options in each of the four areas. The app uses the original planning model: internal question weights, 0–4 preparation levels and a sensitivity margin. Unknown answers widen the range; neutral rank and award choices are excluded. Conservative academic ceilings of 37, 42 or 50 are app assumptions inspired by the published bands, not compulsory JCU rules. The range is not a statistical confidence interval.')
                st.write('Your CFD skills, GPA target and publication target in stage 1 are supervision preferences. They do not create an official JCU eligibility rule or fixed publication bonus in stage 2. Qualification equivalence, relative opportunity, project detail, the applicant pool, priority routes and available funding still need formal consideration.')
                st.markdown('[JCU scholarship rubric ↗](https://www.jcu.edu.au/applying-to-jcu/domestic/hdr-applications/Scholarship-Scoring-Rubric_Final.pdf) · [Scholarship procedure ↗](https://www.jcu.edu.au/policy/academic-governance/research-education/scholarship-scoring-procedure) · [International scholarships ↗](https://www.jcu.edu.au/graduate-research-school/hdr-candidates/postgraduate-research-scholarships/hdr-scholarships-for-international-candidates)')
                st.caption(f'Sources reviewed {REVIEW_DATE}. Check the JCU website for current requirements and dates.')

if selected_stage:
    with st.container(key='progress_tools'):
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
