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

test('four sectors distinguish red, amber, green and unexplored grey', async () => {
  const {doc}=await mount();
  const arcs=[...doc.querySelectorAll('.sector-arc')];
  assert.equal(arcs.length,4);
  assert.deepEqual(arcs.map(x=>x.getAttribute('stroke')),['rgb(245,84,46)','rgb(242,195,39)','rgb(0,139,110)','#d9e1e8']);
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

test('rerender replaces old nodes and an empty profile displays no numeric score', async () => {
  const {doc,render,props}=await mount();
  props.data.started=false; props.data.answered=0;
  render(props);
  assert.equal(doc.querySelectorAll('svg').length,1);
  assert.equal(doc.querySelectorAll('.area-button').length,4);
  assert.equal(doc.querySelector('.centre-score').textContent,'Start here');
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
