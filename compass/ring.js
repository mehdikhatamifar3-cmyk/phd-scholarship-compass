export default function ({ parentElement, data, setTriggerValue }) {
  const root = parentElement.querySelector('#compass-ring');
  const isFit = data.mode === 'fit';
  const view = ['dial','areas'].includes(data.view) ? data.view : 'complete';
  const ns = 'http://www.w3.org/2000/svg';
  const grey = '#dce1e3';
  const clamp = value => Math.max(0, Math.min(1, value));
  const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const rgb = channels => `rgb(${channels.join(',')})`;
  function shade(value) {
    if (value === null || value === undefined) return null;
    // A single orange scale: pale peach, the app orange, then a deeper orange.
    const stops = [[255, 226, 212], [245, 84, 46], [204, 59, 26]];
    const strength = clamp(value);
    return strength <= .75
      ? mix(stops[0], stops[1], strength / .75)
      : mix(stops[1], stops[2], (strength - .75) / .25);
  }
  function node(tag, attrs = {}, text) {
    const element = document.createElementNS(ns, tag);
    Object.entries(attrs).forEach(([key, value]) => element.setAttribute(key, String(value)));
    if (text !== undefined) element.textContent = text;
    return element;
  }
  function html(tag, className, text) {
    const element = document.createElement(tag);
    element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }
  function point(angle, radius) {
    const radians = angle * Math.PI / 180;
    return [240 + radius * Math.cos(radians), 240 + radius * Math.sin(radians)];
  }
  function arc(start, end, radius) {
    const a = point(start, radius), b = point(end, radius);
    return `M ${a[0]} ${a[1]} A ${radius} ${radius} 0 ${end - start > 180 ? 1 : 0} 1 ${b[0]} ${b[1]}`;
  }
  function wedge(start, end, outer = 197, inner = 130) {
    const a = point(start, outer), b = point(end, outer);
    const c = point(end, inner), d = point(start, inner);
    const large = end - start > 180 ? 1 : 0;
    return `M ${a[0]} ${a[1]} A ${outer} ${outer} 0 ${large} 1 ${b[0]} ${b[1]} L ${c[0]} ${c[1]} A ${inner} ${inner} 0 ${large} 0 ${d[0]} ${d[1]} Z`;
  }

  const signature = JSON.stringify([isFit, view, data.areas.map(a => [a.id, a.maximum])]);
  let ui = root._ring;
  if (!ui || ui.signature !== signature) {
    root.replaceChildren();
    root.dataset.mode = isFit ? 'fit' : 'scholarship';
    root.dataset.view = view;
    const heading = html('div', 'ring-eyebrow');
    const figure = html('div', 'ring-figure');
    const svg = node('svg', {viewBox: '0 0 480 480', class: 'score-dial', role: 'group',
      'aria-label': isFit ? 'Research preparation. Choose an area to explore it.' : 'Scholarship preparation. Choose a segment to explore its questions.'});
    const defs = node('defs');
    const plate = node('linearGradient', {id: 'dial-plate', x1: '0', y1: '0', x2: '.7', y2: '1'});
    plate.append(node('stop', {offset: '0', 'stop-color': '#edf0f1'}), node('stop', {offset: '1', 'stop-color': '#cbd1d4'}));
    const hub = node('radialGradient', {id: 'dial-hub', cx: '.35', cy: '.25', r: '.9'});
    hub.append(node('stop', {offset: '0', 'stop-color': '#ffffff'}), node('stop', {offset: '1', 'stop-color': '#f5f3ee'}));
    defs.append(plate, hub);
    svg.append(defs);
    const backplate = node('g', {'aria-hidden': 'true', class: 'dial-backplate'});
    backplate.append(node('circle', {cx: 240, cy: 243, r: 203, fill: '#aeb8bd'}),
      node('circle', {cx: 240, cy: 240, r: 203, fill: 'url(#dial-plate)', stroke: '#eef1f2', 'stroke-width': 1}));
    svg.append(backplate);
    const nav = html('div', 'ring-nav');
    nav.setAttribute('role', 'group'); nav.setAttribute('aria-label', 'Explore a preparation area');
    let start = -90;
    const sectors = data.areas.map((area, i) => {
      const end = start + area.maximum * 3.6;
      const angle = (start + end) / 2;
      const colour = node('linearGradient', {id: `dial-sector-${i}`, x1: '0', y1: '0', x2: '.5', y2: '1'});
      const light = node('stop', {offset: '0', class: 'sector-colour'});
      const main = node('stop', {offset: '.55', class: 'sector-colour'});
      const dark = node('stop', {offset: '1', class: 'sector-colour'});
      colour.append(light, main, dark); defs.append(colour);
      const group = node('g', {class: 'ring-sector', role: 'button', tabindex: '0', 'data-area': area.id});
      group.style.setProperty('--lift-x', `${Math.cos(angle * Math.PI / 180) * 6}px`);
      group.style.setProperty('--lift-y', `${Math.sin(angle * Math.PI / 180) * 6}px`);
      const shape = wedge(start + 1.4, end - 1.4);
      const underside = node('path', {d: shape, transform: 'translate(0 4)', class: 'sector-depth'});
      const face = node('path', {d: shape, fill: `url(#dial-sector-${i})`, class: 'sector-arc', stroke: '#ffffff', 'stroke-width': 1.5});
      const edge = node('path', {d: arc(start + 1.6, end - 1.6, 195.5), fill: 'none', stroke: '#ffffff88', 'stroke-width': 1.2, 'pointer-events': 'none'});
      const position = point(angle, 164);
      const number = node('text', {x: position[0], y: position[1] + 5, 'text-anchor': 'middle', class: 'sector-number'}, String(i + 1));
      const title = node('title');
      group.append(underside, face, edge, number, title);
      const open = () => root._ring.trigger('area', area.id);
      group.addEventListener('click', open);
      group.addEventListener('keydown', event => {
        if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); open(); }
      });
      svg.append(group);
      const button = html('button', 'area-button');
      button.type = 'button'; button.dataset.area = area.id;
      const dot = html('span', 'area-dot', String(i + 1));
      const label = html('span', 'area-label');
      const labelText = html('span', 'area-title');
      const sub = document.createElement('small'); label.append(labelText, sub);
      button.append(dot, label); button.addEventListener('click', open); nav.append(button);
      start = end;
      return {group, face, underside, light, main, dark, number, title, button, dot, labelText, sub};
    });
    const tickGroup = node('g', {class: 'completion-ticks', 'aria-hidden': 'true'});
    const ticks = Array.from({length: 64}, (_, i) => {
      const tick = node('path', {d: arc(-90 + i * 5.625 + .9, -90 + (i + 1) * 5.625 - .9, 118), fill: 'none', 'stroke-width': 5.5, class: 'completion-tick'});
      tickGroup.append(tick); return tick;
    });
    svg.append(tickGroup);
    const centre = node('g', {class: 'dial-centre', 'aria-hidden': 'true'});
    centre.append(node('circle', {cx: 240, cy: 243, r: 107, fill: '#77868e30'}),
      node('circle', {cx: 240, cy: 240, r: 107, fill: '#e5e9e9', stroke: '#fff', 'stroke-width': 1.4}),
      node('circle', {cx: 240, cy: 240, r: 100, fill: 'url(#dial-hub)', stroke: '#fff', 'stroke-width': 1.4}));
    svg.append(centre);
    // HTML keeps essential text readable when the SVG becomes smaller on phones.
    const readout = html('div', 'dial-readout'); readout.setAttribute('aria-hidden', 'true');
    const kicker = html('span', 'centre-kicker');
    const score = html('strong', 'centre-score');
    const detail = html('span', 'centre-detail');
    readout.append(kicker, score, detail); figure.append(svg, readout);
    const progress = html('p', 'centre-progress');
    const scale = html('div', 'ring-scale');
    scale.append(html('span', '', 'Developing'), html('span', 'scale-gradient'), html('span', '', 'Stronger'));
    scale.setAttribute('aria-hidden', 'true');
    const note = html('p', 'ring-note');
    const status = html('div', 'ring-status');
    status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite'); status.setAttribute('aria-atomic', 'true');
    if (view === 'dial') {
      root.append(heading, figure, progress, status);
    } else if (view === 'areas') {
      const key = html('div', 'ring-key');
      key.append(note, scale);
      root.append(nav, key);
    } else {
      root.append(heading, figure, progress, nav, scale, note, status);
    }
    ui = root._ring = {signature, heading, sectors, ticks, kicker, score, detail, progress, note, status};
  }
  ui.trigger = setTriggerValue;
  ui.heading.textContent = data.heading || 'YOUR PREPARATION COMPASS';
  data.areas.forEach((area, i) => {
    const item = ui.sectors[i];
    const channels = shade(area.strength);
    const unknown = channels === null;
    const colour = unknown ? grey : rgb(channels);
    const active = data.active === area.id;
    item.group.classList.toggle('active', active);
    item.group.dataset.answered = String(!unknown);
    item.group.dataset.colour = colour;
    item.group.setAttribute('aria-pressed', String(active));
    item.group.setAttribute('aria-label', isFit
      ? `${area.title}: ${area.label}. Open this preparation step.`
      : `${area.title}, weight ${area.maximum} out of 100, ${area.answered} of ${area.total} answered. ${area.label}. Open questions.`);
    item.light.setAttribute('stop-color', unknown ? '#e4e8e9' : rgb(mix(channels, [255, 255, 255], .12)));
    item.main.setAttribute('stop-color', colour);
    item.dark.setAttribute('stop-color', unknown ? '#d3dadd' : rgb(mix(channels, [140, 35, 12], .06)));
    item.underside.setAttribute('fill', unknown ? '#b4bec3' : rgb(mix(channels, [133, 40, 18], .2)));
    const linear = (channels || [220, 225, 227]).map(value => {
      const s = value / 255;
      return s <= .04045 ? s / 12.92 : ((s + .055) / 1.055) ** 2.4;
    });
    const luminance = linear[0] * .2126 + linear[1] * .7152 + linear[2] * .0722;
    const ink = luminance < .179 ? '#ffffff' : '#000000';
    item.number.setAttribute('fill', ink);
    item.title.textContent = `${area.title}: ${area.label}. ${area.answered}/${area.total} explored.`;
    item.button.classList.toggle('selected', active);
    item.button.setAttribute('aria-pressed', String(active));
    item.dot.style.background = colour; item.dot.style.color = ink;
    item.labelText.textContent = area.short;
    item.sub.textContent = isFit ? area.label : `${area.maximum}% weight · ${area.label}`;
  });
  const completed = Math.round(ui.ticks.length * clamp(data.total ? data.answered / data.total : 0));
  ui.ticks.forEach((tick, i) => tick.setAttribute('stroke', i < completed ? '#F5542E' : '#f8fafb'));
  ui.kicker.textContent = data.started ? (isFit ? 'RESEARCH FIT' : 'PLANNING RANGE') : 'YOUR NEXT STEP';
  if (data.started && !isFit) {
    ui.score.replaceChildren(document.createTextNode(`${data.low}–`), document.createElement('wbr'), document.createTextNode(String(data.high)));
  } else {
    ui.score.textContent = data.started ? data.centreValue : 'Start here';
  }
  ui.score.classList.toggle('is-empty', !data.started);
  ui.detail.textContent = data.started ? (isFit ? 'preferences described' : 'out of 100 · indicative') : 'Choose an area';
  ui.progress.textContent = `${data.answered} / ${data.total} ${isFit ? 'areas' : 'questions'} explored`;
  ui.note.textContent = view === 'areas'
    ? 'Choose an area to open its questions. Grey means unanswered.'
    : 'Grey = unanswered. Deeper orange = stronger preparation. ' + (isFit ? 'A conversation starter.' : 'An informal estimate, not a JCU score.');
  const announcement = `${isFit ? 'Research fit' : 'Scholarship preparation'}: ${ui.score.textContent}. ${ui.progress.textContent}.`;
  if (ui.status.textContent !== announcement) ui.status.textContent = announcement;
}
