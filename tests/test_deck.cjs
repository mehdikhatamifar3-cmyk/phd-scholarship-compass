const {readFileSync}=require('node:fs');
const path=require('node:path');
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {JSDOM}=require('jsdom');
const source=readFileSync(path.join(__dirname,'../compass/deck.js'),'utf8');

async function mount(){
 const dom=new JSDOM('<main><div id="journey-deck-root"></div></main>');
 const render=(await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'))).default;
 const events=[];
 const props={parentElement:dom.window.document.querySelector('main'),data:{active:null,fitStarted:false,fitMet:0,scholarStarted:false,low:0,high:100},setTriggerValue:(...args)=>events.push(args)};
 render(props);
 return {doc:dom.window.document,dom,render,props,events};
}

test('landing has two accessible cards without revealing their backs',async()=>{
 const {doc}=await mount();
 assert.equal(doc.querySelectorAll('.path-card').length,2);
 assert.equal(doc.querySelector('.path-deck').dataset.active,'home');
 assert.equal(doc.querySelectorAll('.card-back[aria-hidden="true"]').length,2);
 assert.equal(doc.querySelectorAll('button.card-front').length,2);
});
test('opening a card flips its state and parks the other card',async()=>{
 const {doc,events}=await mount();
 doc.querySelector('[data-stage="fit"] .card-front').click();
 assert.equal(doc.querySelector('[data-stage="fit"]').dataset.state,'active');
 assert.equal(doc.querySelector('[data-stage="scholarship"]').dataset.state,'parked');
 assert.deepEqual(events,[['open','fit']]);
 assert.equal(doc.querySelector('[data-stage="fit"] .card-back').getAttribute('aria-hidden'),'false');
});
test('switching cards and returning home emits the appropriate route',async()=>{
 const {doc,events}=await mount();
 doc.querySelector('[data-stage="fit"] .card-front').click();
 doc.querySelector('[data-stage="scholarship"] .card-front').click();
 doc.querySelector('[data-stage="scholarship"] .back-home').click();
 assert.equal(doc.querySelector('.path-deck').dataset.active,'home');
 assert.deepEqual(events,[['open','fit'],['open','scholarship'],['open','home']]);
});
test('escape returns to both cards',async()=>{
 const {doc,dom,events}=await mount();
 doc.querySelector('[data-stage="fit"] .card-front').click();
 doc.querySelector('#journey-deck-root').dispatchEvent(new dom.window.KeyboardEvent('keydown',{key:'Escape'}));
 assert.equal(doc.querySelector('.path-deck').dataset.active,'home');
 assert.deepEqual(events.at(-1),['open','home']);
});
test('score updates keep the deck nodes and active selection intact',async()=>{
 const {doc,render,props}=await mount();
 const original=doc.querySelector('.path-deck');
 props.data.active='scholarship';props.data.scholarStarted=true;props.data.low=54;props.data.high=72;
 render(props);
 assert.equal(doc.querySelector('.path-deck'),original);
 assert.equal(original.dataset.active,'scholarship');
 assert.match(doc.querySelector('.scholar-summary').textContent,/54–72/);
});
