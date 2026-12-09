// Optional DOM checks: install jsdom, then run node --test tests/test_ring.cjs.
// These verify rendering and event wiring, not a browser's visual layout.
const {readFileSync} = require('node:fs');
const path = require('node:path');
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {JSDOM} = require('jsdom');
const source = readFileSync(path.join(__dirname, '../compass/ring.js'), 'utf8');

async function mount(strengths = [0, .5, 1, null]) {
  const dom = new JSDOM('<div id="parent"><div id="compass-ring"></div></div>');
  global.document = dom.window.document;
  const render = (await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'))).default;
  const events = [];
  const ids = ['academic','skills','project','team'];
  const data = {active:'academic', started:true, answered:10, total:21, low:40, high:72,
    areas:ids.map((id,i) => ({id,title:id,short:id,maximum:[50,20,15,15][i],answered:i+1,total:6,strength:strengths[i],label:'Example status'}))};
  const props = {parentElement:document.querySelector('#parent'),data,setTriggerValue:(...args)=>events.push(args)};
  render(props);
  return {dom,doc:dom.window.document,events,render,props};
}

test('four sectors use progressively deeper orange and unexplored grey', async () => {
  const {doc}=await mount();
  const arcs=[...doc.querySelectorAll('.sector-arc')];
  assert.equal(arcs.length,4);
  assert.deepEqual([...doc.querySelectorAll('.ring-sector')].map(x=>x.dataset.colour),['rgb(255,226,212)','rgb(248,131,101)','rgb(204,59,26)','#dce1e3']);
  assert.equal(doc.querySelector('.centre-score').textContent,'40–72');
  assert.equal(doc.querySelector('.centre-progress').textContent,'10 / 21 questions explored');
});

test('sector click and keyboard activation emit an area trigger', async () => {
  const {doc,dom,events}=await mount();
  doc.querySelector('g[data-area="skills"]').dispatchEvent(new dom.window.Event('click'));
  doc.querySelector('g[data-area="team"]').dispatchEvent(new dom.window.KeyboardEvent('keydown',{key:'Enter'}));
  assert.deepEqual(events,[['area','skills'],['area','team']]);
});

test('accessible card buttons navigate, and weights appear in labels', async () => {
  const {doc,dom,events}=await mount();
  doc.querySelector('button[data-area="project"]').dispatchEvent(new dom.window.Event('click'));
  assert.deepEqual(events,[['area','project']]);
  assert.match(doc.querySelector('g[data-area="academic"]').getAttribute('aria-label'),/weight 50 out of 100/);
  assert.equal(doc.querySelectorAll('.area-button[aria-pressed="true"]').length,1);
});

test('rerender preserves the dial and an empty profile displays no numeric score', async () => {
  const {doc,render,props}=await mount();
  const original=doc.querySelector('svg');
  props.data.started=false; props.data.answered=0;
  render(props);
  assert.equal(doc.querySelectorAll('svg').length,1);
  assert.equal(doc.querySelectorAll('.area-button').length,4);
  assert.equal(doc.querySelector('.centre-score').textContent,'Start here');
  assert.equal(doc.querySelector('svg'),original);
});

test('an unanswered profile is all grey while an answered zero is pale orange', async () => {
  const {doc,render,props}=await mount([null,null,null,null]);
  assert.ok([...doc.querySelectorAll('.ring-sector')].every(x=>x.dataset.colour==='#dce1e3'));
  props.data.areas[0].strength=0;
  render(props);
  assert.equal(doc.querySelector('[data-area="academic"]').dataset.colour,'rgb(255,226,212)');
  assert.equal(doc.querySelector('[data-area="academic"]').dataset.answered,'true');
  assert.equal(doc.querySelector('[data-area="team"]').dataset.answered,'false');
});

test('retained sectors use the latest trigger callback and support Space', async () => {
  const {doc,dom,render,props,events}=await mount();
  const group=doc.querySelector('g[data-area="skills"]');
  const updated=[];
  props.setTriggerValue=(...args)=>updated.push(args);
  props.data.active='skills';
  render(props);
  assert.equal(doc.querySelector('g[data-area="skills"]'),group);
  group.dispatchEvent(new dom.window.KeyboardEvent('keydown',{key:' ',cancelable:true}));
  assert.deepEqual(updated,[['area','skills']]);
  assert.deepEqual(events,[]);
  assert.equal(group.getAttribute('aria-pressed'),'true');
});

test('completion ticks follow answered questions and return to grey on reset', async () => {
  const {doc,render,props}=await mount();
  assert.equal(doc.querySelectorAll('.completion-tick[stroke="#F5542E"]').length,30);
  props.data.answered=21;
  render(props);
  assert.equal(doc.querySelectorAll('.completion-tick[stroke="#F5542E"]').length,64);
  props.data.answered=0;
  render(props);
  assert.equal(doc.querySelectorAll('.completion-tick[stroke="#F5542E"]').length,0);
  assert.match(doc.querySelector('[role="status"]').textContent,/0 \/ 21 questions explored/);
});

test('research-fit mode counts preferences without presenting an official score', async () => {
  const {doc,render,props}=await mount();
  props.data.mode='fit'; props.data.total=8; props.data.answered=8;
  props.data.centreLabel='PREFERENCES DESCRIBED'; props.data.centreValue='8 / 8';
  props.data.centreDetail='a starting point for discussion';
  props.data.areas=Array.from({length:8},(_,i)=>({id:'fit'+i,title:'Preference '+i,short:'Preference '+i,maximum:12.5,answered:1,total:1,strength:1,label:'Described'}));
  render(props);
  assert.equal(doc.querySelectorAll('.ring-sector').length,8);
  assert.equal(doc.querySelector('.centre-score').textContent,'8 / 8');
  assert.equal(doc.querySelector('.centre-progress').textContent,'8 / 8 areas explored');
  assert.ok(!doc.querySelector('svg').textContent.includes('out of 100'));
  assert.ok(!doc.querySelector('.ring-sector').getAttribute('aria-label').includes('weight'));
});

test('dial view keeps the live score and sector navigation without a tall legend', async () => {
  const {doc,render,props,events}=await mount();
  props.data.view='dial';
  render(props);
  assert.equal(doc.querySelectorAll('.score-dial').length,1);
  assert.equal(doc.querySelectorAll('.ring-nav,.ring-scale,.ring-note').length,0);
  assert.equal(doc.querySelector('.centre-score').textContent,'40–72');
  doc.querySelector('g[data-area="project"]').dispatchEvent(new doc.defaultView.Event('click'));
  assert.deepEqual(events,[['area','project']]);
});

test('area view supplies a separate live legend with working navigation and retained focus nodes', async () => {
  const {doc,render,props,events}=await mount();
  props.data.view='areas';
  render(props);
  assert.equal(doc.querySelectorAll('.score-dial,.dial-readout,.centre-progress,[role="status"]').length,0);
  assert.equal(doc.querySelectorAll('.area-button').length,4);
  const button=doc.querySelector('button[data-area="skills"]');
  button.dispatchEvent(new doc.defaultView.Event('click'));
  assert.deepEqual(events,[['area','skills']]);
  props.data.active='skills'; props.data.areas[1].strength=1;
  render(props);
  assert.equal(doc.querySelector('button[data-area="skills"]'),button);
  assert.equal(button.getAttribute('aria-pressed'),'true');
  assert.equal(button.querySelector('.area-dot').style.background,'rgb(204, 59, 26)');
});
