// Enhance the native controls without replacing their text, values or events.
export default function ({parentElement}) {
  const anchor=parentElement.querySelector('#dropdown-support');
  if (anchor._readabilityCleanup) return anchor._readabilityCleanup;
  const doc=parentElement.ownerDocument, win=doc.defaultView;
  const fieldSelector=':is(.st-key-fit_workspace,.st-key-scholarship_workspace) :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) input[role="combobox"]';
  const motion=win.matchMedia('(prefers-reduced-motion: reduce)');
  const compact=win.matchMedia('(hover: none), (pointer: coarse), (max-width: 720px)');
  const menus=new Set(), listeners=[];
  let modality='pointer', running=null, prepareFrame=0, disposed=false;
  let describedInput=null, dismissedInput=null;
  const tip=doc.createElement('div');
  tip.id='compass-full-answer';
  tip.className='compass-full-answer';
  tip.setAttribute('role','tooltip');
  tip.hidden=true;
  doc.body.appendChild(tip);

  function listen(target,type,handler,options) {
    target.addEventListener(type,handler,options);
    listeners.push(()=>target.removeEventListener(type,handler,options));
  }
  function hideTip() {
    tip.hidden=true;
    if (describedInput) {
      const ids=(describedInput.getAttribute('aria-describedby') || '').split(/\s+/).filter(id=>id && id!==tip.id);
      if (ids.length) describedInput.setAttribute('aria-describedby',ids.join(' '));
      else describedInput.removeAttribute('aria-describedby');
      describedInput=null;
    }
  }
  function showFullAnswer() {
    const input=doc.activeElement;
    if (!input?.matches?.(fieldSelector) || input===dismissedInput ||
        !(modality==='keyboard' || compact.matches || motion.matches)) {
      hideTip();
      return;
    }
    const expanded=input.getAttribute('aria-expanded')==='true';
    const multiple=!!input.closest('[data-testid="stMultiSelect"]');
    let target=input, text=input.value, preferAbove=false;
    // Multi-select menus use fixed-height virtual rows. Keep that layout and
    // provide a complete preview for the active choice instead of overlapping rows.
    if (multiple && expanded) {
      const option=doc.getElementById(input.getAttribute('aria-activedescendant'));
      target=option?.querySelector('[data-item-hl]');
      text=target?.textContent;
      preferAbove=true;
    } else if (expanded || multiple) { hideTip(); return; }
    if (!target || target.scrollWidth<=target.clientWidth+3 || !text) { hideTip(); return; }
    const box=(preferAbove ? target.closest('[role="listbox"]') : input).getBoundingClientRect();
    if (box.bottom<0 || box.top>win.innerHeight) { hideTip(); return; }
    if (describedInput!==input) {
      hideTip();
      const ids=new Set((input.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean));
      ids.add(tip.id);
      input.setAttribute('aria-describedby',[...ids].join(' '));
      describedInput=input;
    }
    if (tip.textContent!==text) tip.textContent=text;
    tip.style.width=Math.min(Math.max(box.width,280),win.innerWidth-24)+'px';
    tip.hidden=false;
    // Measure after unhiding, and keep the complete answer within the viewport.
    tip.style.left=Math.max(12,Math.min(box.left,win.innerWidth-tip.offsetWidth-12))+'px';
    const height=tip.offsetHeight;
    const below=box.bottom+8;
    tip.style.top=Math.max(12,preferAbove && box.top-height-8>=12 ? box.top-height-8 :
      below+height<=win.innerHeight-12 ? below : box.top-height-8)+'px';
  }
  function stop(reset=true) {
    if (!running) return;
    win.cancelAnimationFrame(running.frame);
    if (reset && running.element.isConnected) running.element.scrollLeft=0;
    running=null;
  }
  function setModality(next) {
    modality=next;
    for (const menu of menus) menu.classList.toggle('compass-keyboard-options',next==='keyboard');
  }
  function inputFor(menu) {
    return [...doc.querySelectorAll(fieldSelector)].find(input=>
      (input.getAttribute('aria-controls') || '').split(/\s+/).includes(menu.id));
  }
  function prepare() {
    prepareFrame=0;
    if (disposed) return;
    for (const menu of [...menus]) if (!menu.isConnected) menus.delete(menu);
    for (const menu of doc.querySelectorAll('[role="listbox"]')) {
      if (!inputFor(menu)) continue;
      menus.add(menu);
      menu.classList.add('compass-answer-options');
      menu.classList.toggle('compass-keyboard-options',modality==='keyboard');
    }
    if (running && (!running.element.isConnected || running.element.scrollWidth<=running.element.clientWidth+3)) stop();
    showFullAnswer();
  }
  function schedule() {
    if (!prepareFrame && !disposed) prepareFrame=win.requestAnimationFrame(prepare);
  }
  function scrollTarget(target) {
    if (!(target instanceof win.Element)) return null;
    const option=target.closest('.compass-answer-options [role="option"]');
    if (option) return option.querySelector('[data-item-hl]');
    const input=target.closest(fieldSelector);
    return input && !input.closest('[data-testid="stMultiSelect"]') ? input : null;
  }
  function start(element) {
    if (!element || running?.element===element || motion.matches || compact.matches ||
        element.scrollWidth<=element.clientWidth+3 ||
        (element.matches('input') && element.getAttribute('aria-expanded')==='true')) return;
    stop();
    element.scrollLeft=0;
    const state={element,frame:0,position:0,direction:1,last:0,pauseUntil:win.performance.now()+650};
    running=state;
    function frame(now) {
      if (running!==state) return;
      if (!element.isConnected || motion.matches || compact.matches) { stop(); return; }
      const distance=element.scrollWidth-element.clientWidth;
      if (distance<=3) { stop(); return; }
      if (now>=state.pauseUntil) {
        const seconds=Math.min((now-(state.last || now))/1000,.05);
        const next=state.position+state.direction*44*seconds;
        state.position=Math.max(0,Math.min(distance,next));
        element.scrollLeft=state.position;
        if (next>=distance || next<=0) {
          state.direction*=-1;
          state.pauseUntil=now+1400;
        }
      }
      state.last=now;
      state.frame=win.requestAnimationFrame(frame);
    }
    state.frame=win.requestAnimationFrame(frame);
  }
  function pointerOver(event) {
    if (event.pointerType==='touch') return;
    setModality('pointer');
    hideTip();
    const next=scrollTarget(event.target);
    if (running && running.element!==next) stop();
    start(next);
  }
  function pointerOut(event) {
    if (running && scrollTarget(event.relatedTarget)!==running.element) stop();
  }
  function pointerDown(event) {
    setModality(event.pointerType==='touch' ? 'touch' : 'pointer');
    dismissedInput=null;
    stop();
    hideTip();
    schedule();
  }
  function keyDown(event) {
    if (event.key==='Tab' || event.target?.matches?.(fieldSelector)) {
      setModality('keyboard');
      stop();
      if (event.key==='Escape') {
        dismissedInput=doc.activeElement;
        hideTip();
      }
      schedule();
    }
  }
  function focusIn(event) {
    if (event.target!==dismissedInput) dismissedInput=null;
    schedule();
  }
  function preferencesChanged() { stop(); schedule(); }
  listen(doc,'pointerover',pointerOver);
  listen(doc,'pointerout',pointerOut);
  listen(doc,'pointerdown',pointerDown,true);
  listen(doc,'keydown',keyDown,true);
  listen(doc,'focusin',focusIn);
  listen(doc,'focusout',hideTip);
  listen(doc,'input',()=>{ stop(false); schedule(); });
  listen(doc,'visibilitychange',()=>{ if(doc.hidden) { stop(); hideTip(); } });
  listen(win,'resize',preferencesChanged);
  listen(win,'scroll',hideTip,true);
  listen(motion,'change',preferencesChanged);
  listen(compact,'change',preferencesChanged);
  const observer=new win.MutationObserver(schedule);
  observer.observe(doc.body,{subtree:true,childList:true,attributes:true,
    attributeFilter:['aria-controls','aria-expanded','aria-activedescendant','value']});
  prepare();

  function cleanup() {
    disposed=true;
    stop();
    win.cancelAnimationFrame(prepareFrame);
    observer.disconnect();
    for (const remove of listeners) remove();
    for (const menu of menus) menu.classList.remove('compass-answer-options','compass-keyboard-options');
    hideTip();
    tip.remove();
    delete anchor._readabilityCleanup;
  }
  anchor._readabilityCleanup=cleanup;
  return cleanup;
}
