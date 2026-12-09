export default function ({parentElement, data, setTriggerValue}) {
  const root = parentElement.querySelector('#journey-deck-root');
  if (!root._journey) {
    root.innerHTML = `
      <div class="path-deck" data-active="home" aria-label="Choose your research path">
        <article class="path-card about-card" data-stage="about" data-state="closed">
          <button class="card-front" type="button" aria-label="Meet Dr Khatamifar" aria-expanded="false">
            <span class="card-top"><span>01 / MEET YOUR SUPERVISOR</span><span class="corner-arrow" aria-hidden="true">↗</span></span>
            <img class="card-portrait" alt="Dr Mehdi Khatamifar" width="88" height="88" decoding="async">
            <span class="card-title">Dr Mehdi<br>Khatamifar.</span><span class="parked-title">Meet me</span>
            <span class="card-description">Senior Lecturer<br>Mechanical Engineering<br>James Cook University</span>
            <span class="card-tags"><span>CFD</span><span>FEM</span><span>AI / ML</span></span>
            <span class="ticket-seam" aria-hidden="true"></span>
            <span class="card-bottom"><span><b>Meet your supervisor</b><small>Research & contact</small></span><span class="open-arrow" aria-hidden="true">↗</span></span>
          </button>
          <div class="card-back" aria-hidden="true" inert>
            <div class="back-toolbar"><span class="back-step"><i></i>01 / MEET YOUR SUPERVISOR</span><button class="back-home" type="button" aria-label="Back to all cards">← All paths</button></div>
            <h2>Meet Dr Mehdi Khatamifar.</h2><p>Senior Lecturer in Mechanical Engineering · James Cook University.</p><span class="page-header-seam" aria-hidden="true"></span>
          </div>
        </article>
        <article class="path-card fit-card" data-stage="fit" data-state="closed">
          <button class="card-front" type="button" aria-label="Open PhD with me" aria-expanded="false">
            <span class="card-top"><span>02 / START WITH THE FIT</span><span class="corner-arrow" aria-hidden="true">↗</span></span>
            <span class="card-symbol cfd-symbol" aria-hidden="true"><svg viewBox="0 0 96 80" data-icon="cfd-flow"><title>CFD airflow around an engineering profile</title><g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M8 16H88M8 26C28 26 37 14 57 19S77 26 88 26M8 39C20 39 24 25 43 25S70 33 88 35" stroke="#0067AD" stroke-width="2"/><path d="M8 46C20 46 25 57 44 56S70 46 88 46M8 60C31 60 34 68 53 65S74 59 88 59" stroke="#00AEDE" stroke-width="2"/><path d="M24 42C34 29 59 33 78 42C56 42 39 49 24 42Z" fill="#0067AD18" stroke="#0067AD" stroke-width="2.2"/><path d="m83 12 5 4-5 4m0 35 5 4-5 4" stroke="#0067AD" stroke-width="2"/></g><circle cx="24" cy="42" r="3" fill="#F5542E"/></svg></span>
            <span class="card-title">PhD<br>with me.</span><span class="parked-title">Research fit</span>
            <span class="card-description">Find where your interests and experience meet my engineering research.</span>
            <span class="card-tags"><span>CFD</span><span>CODING</span><span>AI / ML</span></span>
            <span class="ticket-seam" aria-hidden="true"></span>
            <span class="card-bottom"><span><b>Explore your research fit</b><small class="fit-summary">8 areas · one conversation</small></span><span class="open-arrow" aria-hidden="true">↗</span></span>
          </button>
          <div class="card-back" aria-hidden="true" inert>
            <div class="back-toolbar"><span class="back-step"><i></i>02 / PHD WITH ME</span><button class="back-home" type="button" aria-label="Back to all cards">← All paths</button></div>
            <h2>Start with your research fit.</h2><p>Explore your interests, technical experience and qualifications. Your ring updates as you go.</p><span class="page-header-seam" aria-hidden="true"></span>
          </div>
        </article>
        <article class="path-card scholarship-card" data-stage="scholarship" data-state="closed">
          <button class="card-front" type="button" aria-label="Open scholarship preparation" aria-expanded="false">
            <span class="card-top"><span>03 / BUILD THE APPLICATION</span><span class="corner-arrow" aria-hidden="true">↗</span></span>
            <span class="card-symbol" aria-hidden="true"><svg viewBox="0 0 90 76"><circle cx="45" cy="38" r="27" fill="none" stroke="currentColor" stroke-width="8" stroke-dasharray="80 10 35 10 25 10" transform="rotate(-90 45 38)"/><path d="m35 39 8 8 15-18" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
            <span class="card-title">Scholarship<br>preparation.</span><span class="parked-title">Scholarship</span>
            <span class="card-description">See what is taking shape, what needs work and where to focus next.</span>
            <span class="card-tags"><span>ACADEMICS</span><span>RESEARCH</span><span>IMPACT</span></span>
            <span class="ticket-seam" aria-hidden="true"></span>
            <span class="card-bottom"><span><b>Shape a stronger application</b><small class="scholar-summary">4 areas · 21 guided choices</small></span><span class="open-arrow" aria-hidden="true">↗</span></span>
          </button>
          <div class="card-back" aria-hidden="true" inert>
            <div class="back-toolbar"><span class="back-step"><i></i>03 / SCHOLARSHIP PREPARATION</span><button class="back-home" type="button" aria-label="Back to all cards">← All paths</button></div>
            <h2>Build your scholarship picture.</h2><p>Make the detailed selections, explore your indicative range and choose a useful next step.</p><span class="page-header-seam" aria-hidden="true"></span>
          </div>
        </article>
      </div>`;

    const state = {active:null, serverActive:undefined, emit:setTriggerValue};
    const deck = root.querySelector('.path-deck');
    const setActive = (stage, notify=false) => {
      const next = ['about','fit','scholarship'].includes(stage) ? stage : null;
      state.active=next;
      deck.dataset.active=next || 'home';
      for (const card of root.querySelectorAll('.path-card')) {
        const active=card.dataset.stage===next;
        card.dataset.state=active ? 'active' : next ? 'parked' : 'closed';
        const front=card.querySelector('.card-front'), back=card.querySelector('.card-back');
        front.setAttribute('aria-expanded',String(active));
        front.setAttribute('aria-hidden',String(active));
        front.inert=active;
        back.setAttribute('aria-hidden',String(!active));
        back.inert=!active;
      }
      if (notify) state.emit('open',next || 'home');
    };
    for (const card of root.querySelectorAll('.path-card')) {
      card.querySelector('.card-front').addEventListener('click',() => state.navigate(card.dataset.stage));
      card.querySelector('.back-home').addEventListener('click',() => state.navigate(null));
    }
    root.addEventListener('keydown',event => {
      if(event.key==='Escape' && state.active) {
        const previous=state.active;
        state.navigate(null,previous);
      }
    });
    state.setActive=setActive;
    root._journey=state;
    state.motion=journeyMotion(root,state);
    state.navigate=state.motion.navigate;
  }
  const state=root._journey;
  state.emit=setTriggerValue;
  const portrait=root.querySelector('.card-portrait');
  if (data.portraitUrl && portrait.getAttribute('src')!==data.portraitUrl) portrait.src=data.portraitUrl;
  if (data.role && data.university) {
    root.querySelector('.about-card .card-description').replaceChildren(document.createTextNode(data.role),document.createElement('br'),document.createTextNode(data.university));
    root.querySelector('.about-card .card-back p').textContent=`${data.role} · ${data.university}.`;
  }
  const serverActive=data.active || null;
  if (serverActive!==state.serverActive) {
    state.serverActive=serverActive;
    state.setActive(serverActive);
  }
  root.querySelector('.fit-summary').textContent=data.fitStarted ? `${data.fitMet} / 8 preferences described` : '8 areas · one conversation';
  root.querySelector('.scholar-summary').textContent=data.scholarStarted ? `${data.low}–${data.high} / 100 · indicative range` : '4 areas · 21 guided choices';
  // A component data update keeps the controller. Actual unmounts release it.
  const motion=state.motion;
  return () => queueMicrotask(() => { if(!root.isConnected) motion.dispose(); });
}

function journeyMotion(root,state) {
  const doc=root.ownerDocument, win=doc.defaultView, html=doc.documentElement;
  const stages=['about','fit','scholarship'];
  let busy=false, queued=null, current=null, disposed=false;
  const reduce=()=>win.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const workspaces='.st-key-about_workspace,.st-key-fit_workspace,.st-key-scholarship_workspace';

  function focusCard(stage) {
    root.querySelector(`[data-stage="${stage}"] .card-front`)?.focus({preventScroll:true});
  }
  function top() {
    for (const element of [doc.scrollingElement,doc.querySelector('[data-testid="stAppViewContainer"]'),doc.querySelector('[data-testid="stMain"]')]) {
      if(element && element.scrollTop) element.scrollTop=0;
    }
  }
  function pageReady(next) {
    if(state.serverActive!==next) return false;
    if(next===null) return !!doc.querySelector('.landing-nav') && !doc.querySelector(workspaces);
    const page=doc.querySelector('.st-key-'+next+'_workspace');
    return !!page && !doc.querySelector('.landing-nav') && doc.querySelectorAll(workspaces).length===1 &&
      !!page.querySelector(next==='about' ? '.supervisor-photo img' : '[data-testid="stSelectbox"]');
  }
  function settled(next,job) {
    return new Promise(resolve=>{
      let quiet=0, done=false;
      const observer=new win.MutationObserver(check);
      const limit=win.setTimeout(()=>finish(false),1800);
      function finish(ready) {
        if(done) return;
        done=true;
        observer.disconnect();win.clearTimeout(quiet);win.clearTimeout(limit);
        job.cancelWait=null;
        resolve(ready);
      }
      function check() {
        win.clearTimeout(quiet);
        if(pageReady(next)) quiet=win.setTimeout(()=>finish(pageReady(next)),70);
      }
      job.cancelWait=()=>finish(false);
      observer.observe(doc.body,{subtree:true,childList:true,attributes:true,
        attributeFilter:['class','style','data-active','data-state']});
      check();
    });
  }
  function clear(job) {
    if(current!==job) return;
    job.cancelWait?.();
    delete html.dataset.journeyMode;delete html.dataset.journeyFrom;delete html.dataset.journeyTo;
    html.classList.remove('journey-fade-out','journey-fade-in');
    current=null;busy=false;
    if(job.focus && !state.active) focusCard(job.focus);
    else if(state.active) {
      const heading=root.querySelector(`[data-stage="${state.active}"] .card-back h2`);
      if(heading) {heading.tabIndex=-1;heading.focus({preventScroll:true});}
    }
    if(queued) {
      const next=queued;queued=null;
      navigate(next.stage,next.focus);
    }
  }
  async function fallback(job,update) {
    html.dataset.journeyMode='fallback';
    html.classList.add('journey-fade-out');
    await new Promise(resolve=>win.setTimeout(resolve,130));
    if(disposed) return;
    await update();
    if(disposed || current!==job) return;
    html.classList.remove('journey-fade-out');
    html.classList.add('journey-fade-in');
    await new Promise(resolve=>win.setTimeout(resolve,250));
    clear(job);
  }
  function navigate(stage,focus=null) {
    const next=stages.includes(stage) ? stage : null;
    if(next===null && !focus) focus=state.active;
    if(disposed) return;
    if(busy) {
      queued={stage:next,focus};
      current.transition?.skipTransition();
      return;
    }
    if(next===state.active) return;
    // Preserve the original forward flip; reduced-motion changes are immediate.
    if(!state.active || reduce() || !win.requestAnimationFrame) {
      state.setActive(next,true);
      if(focus && next===null) focusCard(focus);
      return;
    }
    const job={from:state.active,to:next,focus,transition:null,cancelWait:null,applied:false};
    busy=true;current=job;
    html.dataset.journeyFrom=job.from;
    html.dataset.journeyTo=next || 'home';
    async function update() {
      if(disposed) return;
      if(!job.applied) {job.applied=true;state.setActive(next,true);}
      const ready=await settled(next,job);
      if(disposed) return;
      top();
      if(!ready) job.transition?.skipTransition();
    }
    if(typeof doc.startViewTransition!=='function') {
      fallback(job,update).catch(()=>clear(job));
      return;
    }
    html.dataset.journeyMode='native';
    try {
      const transition=doc.startViewTransition(update);
      job.transition=transition;
      transition.ready.catch(()=>{});
      transition.finished.then(()=>clear(job),()=>clear(job));
    } catch {
      update().then(()=>clear(job),()=>clear(job));
    }
  }
  function continueToFit(event) {
    if(!event.target?.closest?.('.st-key-continue_to_fit button')) return;
    event.preventDefault();event.stopImmediatePropagation();
    navigate('fit');
  }
  doc.addEventListener('click',continueToFit,true);
  return {navigate,dispose() {
    disposed=true;queued=null;
    doc.removeEventListener('click',continueToFit,true);
    if(current) {current.transition?.skipTransition();current.cancelWait?.();clear(current);}
  }};
}
