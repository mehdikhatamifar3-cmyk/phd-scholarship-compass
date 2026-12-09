export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector('#compass-ring');
  root.replaceChildren();
  const ns = 'http://www.w3.org/2000/svg';
  function svgNode(tag, attrs, text) {
    const el = document.createElementNS(ns, tag);
    Object.entries(attrs || {}).forEach(([key, value]) => el.setAttribute(key, String(value)));
    if (text !== undefined) el.textContent = text;
    return el;
  }
  function point(angle, radius) {
    const radians = angle * Math.PI / 180;
    return [200 + radius * Math.cos(radians), 200 + radius * Math.sin(radians)];
  }
  function arc(start, end, radius) {
    const a = point(start, radius), b = point(end, radius);
    return `M ${a[0]} ${a[1]} A ${radius} ${radius} 0 ${end - start > 180 ? 1 : 0} 1 ${b[0]} ${b[1]}`;
  }
  function colour(value) {
    if (value === null) return '#d9e1e8';
    const stops = [[224, 83, 78], [228, 169, 53], [24, 154, 111]];
    const scaled = Math.max(0, Math.min(1, value)) * 2;
    const i = Math.min(1, Math.floor(scaled)), t = scaled - i;
    return `rgb(${stops[i].map((a, k) => Math.round(a + (stops[i + 1][k] - a) * t)).join(',')})`;
  }
  const heading = document.createElement('div');
  heading.className = 'ring-eyebrow'; heading.textContent = 'YOUR PREPARATION COMPASS'; root.appendChild(heading);
  const svg = svgNode('svg', {viewBox:'0 0 400 400', role:'group', 'aria-label':'Scholarship preparation. Choose a segment to explore its questions.'});
  let start = -90;
  data.areas.forEach((area, i) => {
    const end = start + area.maximum * 3.6;
    const active = data.active === area.id;
    const group = svgNode('g', {class:`ring-sector ${active ? 'active' : ''}`, role:'button', tabindex:'0', 'aria-label':`${area.title}, weight ${area.maximum} out of 100, ${area.answered} of ${area.total} answered. Open questions.`, 'aria-pressed':String(active), 'data-area':area.id});
    group.appendChild(svgNode('path', {d:arc(start + 3, end - 3, 145), stroke:colour(area.strength), 'stroke-width':active ? 39 : 33, 'stroke-linecap':'round', fill:'none', class:'sector-arc'}));
    const angle = (start + end) / 2, pos = point(angle, 145);
    group.appendChild(svgNode('text', {x:pos[0], y:pos[1]+5, 'text-anchor':'middle', class:'sector-number', fill:area.strength === null ? '#45546b' : '#fff'}, String(i+1)));
    group.appendChild(svgNode('title', {}, `${area.title}: ${area.label}. ${area.answered}/${area.total} explored.`));
    const open = () => setTriggerValue('area', area.id);
    group.addEventListener('click', open);
    group.addEventListener('keydown', event => { if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); } });
    svg.appendChild(group); start = end;
  });
  svg.appendChild(svgNode('circle', {cx:200, cy:200, r:106, fill:'none', stroke:'#e6edf1', 'stroke-width':2}));
  if (data.answered) {
    const circumference = 2 * Math.PI * 106;
    svg.appendChild(svgNode('circle', {cx:200, cy:200, r:106, fill:'none', stroke:'#198d8b', 'stroke-width':3, 'stroke-linecap':'round', 'stroke-dasharray':`${circumference * data.answered/data.total} ${circumference}`, transform:'rotate(-90 200 200)'}));
  }
  svg.appendChild(svgNode('text', {x:200, y:167, 'text-anchor':'middle', class:'centre-kicker'}, data.started ? 'EXPLORATORY RANGE' : 'ONE STEP AT A TIME'));
  svg.appendChild(svgNode('text', {x:200, y:212, 'text-anchor':'middle', class:'centre-score'}, data.started ? `${data.low}–${data.high}` : 'Start here'));
  svg.appendChild(svgNode('text', {x:200, y:239, 'text-anchor':'middle', class:'centre-detail'}, data.started ? 'out of 100 · app estimate' : 'Explore the four areas'));
  svg.appendChild(svgNode('text', {x:200, y:266, 'text-anchor':'middle', class:'centre-progress'}, `${data.answered} / ${data.total} questions explored`));
  root.appendChild(svg);
  const nav = document.createElement('div'); nav.className = 'ring-nav';
  data.areas.forEach((area, i) => {
    const button = document.createElement('button');
    button.className = `area-button ${data.active === area.id ? 'selected' : ''}`;
    button.setAttribute('aria-pressed', String(data.active === area.id));
    button.setAttribute('data-area', area.id);
    const dot = document.createElement('span'); dot.className='area-dot'; dot.style.background=colour(area.strength); dot.textContent=String(i+1);
    const label=document.createElement('span'); label.className='area-label'; label.textContent=area.short;
    const sub=document.createElement('small'); sub.textContent=`${area.maximum}% weight · ${area.label}`; label.appendChild(sub);
    button.append(dot, label); button.addEventListener('click', () => setTriggerValue('area', area.id)); nav.appendChild(button);
  });
  root.appendChild(nav);
  const note=document.createElement('p'); note.className='ring-note'; note.textContent='Grey = not explored. Red → amber → green = stronger self-reported preparation. Green does not predict a scholarship.'; root.appendChild(note);
}
