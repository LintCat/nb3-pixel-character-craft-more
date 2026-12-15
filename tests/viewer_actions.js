// Run `node tests/viewer_actions.js` from the repo. No DOM package or browser needed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'viewer/index.html'), 'utf8');
const catalog = JSON.parse(fs.readFileSync(path.join(root, 'mannequins/actions/ACTIONS_CATALOG.json')));

// Only the DOM operations used by the action tab and the shared tab switcher.
class Element {
  children = [];
  dataset = {};
  handlers = {};
  style = {};
  classes = new Set();
  classList = { toggle: (k, on) => on ? this.classes.add(k) : this.classes.delete(k) };
  appendChild(child) { this.children.push(child); }
  replaceChildren() { this.children = []; }
  setAttribute(k, value) { this[k] = value; }
  removeAttribute(k) { delete this[k]; }
  addEventListener(k, fn) { this.handlers[k] = fn; }
  click() { if (!this.disabled) this.handlers.click({ currentTarget: this }); }
  querySelector(selector) {
    assert(this.innerHTML.includes(selector.replace('.', '')), selector);
    return this[selector] ??= new Element();
  }
  getContext() {
    const draws = [];
    return this.ctx ??= { canvas: this, draws, clearRect() { draws.length = 0; },
      drawImage(img, ...rect) { draws.push({ path: img.src?.split('?')[0], rect }); } };
  }
}
const nodes = [...html.split('<script>')[0].matchAll(/<\w+\s[^>]*>/g)].map(([tag]) => {
  const el = new Element();
  el.id = tag.match(/\bid="([^"]+)"/)?.[1];
  for (const [, key, value] of tag.matchAll(/\bdata-([\w-]+)(?:="([^"]+)")?/g)) el.dataset[key] = value ?? '';
  return el;
});
const byId = id => { const node = nodes.find(e => e.id === id); assert(node, id); return node; };
const byData = key => nodes.filter(e => key in e.dataset);
const document = { createElement: () => new Element(), getElementById: byId,
  querySelectorAll: selector => byData(selector.match(/^\[data-([\w-]+)\]$/)[1]) };
const window = new Element();
const context = vm.createContext({ document, window, Image: class { complete = true; naturalWidth = 256; } });
const source = html.split('<script>')[1].split('</script>')[0];
// Keep all real handlers, bypass fetching the unrelated catalogs and the RAF loop.
vm.runInContext(source.replace(/\binit\(\);\s*$/, ''), context);
const { mount, view, st, tick, el } = vm.runInContext(`({
  mount: actions => { actionsCatalog = {actions}; buildActionsView(); },
  view: actView, st, tick: tickActions, el: actEl
})`, context);
const pick = (key, val) => byData(key).find(b => b.dataset[key] === String(val)).click();
const filter = key => el('filters').children.find(b => b.dataset.category === key).click();
const dir = row => { pick('actdir', row); tick(0); };
const key = key => window.handlers.keydown({ key, preventDefault() {} });
const draws = () => view.current.ctx.draws;
const files = () => draws().map(d => d.path);
const show = id => { view.tiles.find(t => t.act.id === id).button.click(); tick(0); };

// Validate every real entry, including older fixed-rate sheets and the two-direction fallback.
mount(catalog.actions);
pick('view', 'actions');
assert(byId('global-controls').classes.has('hidden'));
assert.equal(view.tiles.length, catalog.actions.length);
assert.equal(+byId('four-dir-count').textContent, catalog.actions.filter(a => a.dirs === 4).length);
let samples = 0;
for (const a of catalog.actions) {
  show(a.id);
  const attachments = a.attachments || [];
  if (a.category === 'held') {
    assert.equal(attachments.length, 1);
    const [prop] = attachments;
    assert(prop.back && prop.sheet && prop.effect && prop.label && a.composite, a.id);
    assert.equal(el('props').textContent, `${prop.label}：开`);
  }
  assert.equal(el('effects').classes.has('hidden'), !attachments.some(p => p.effect));
  assert.equal(el('composite').classes.has('hidden'), !a.composite);
  assert.equal(el('composite').href, a.composite ? `../${a.composite}` : undefined);
  for (const file of [a.skeleton, a.meta, a.composite, a.partner?.skeleton, a.partner?.ref2CardSE, a.partner?.ref2CardNE,
    ...attachments.flatMap(p => [p.back, p.sheet, p.effect])].filter(Boolean)) assert(fs.existsSync(path.join(root, file)), file);
  for (let i = 0; i < 4; i++) {
    dir(i);
    const ref = i % a.dirs >= 2 ? a.ref2CardNE : a.ref2CardSE;
    assert.equal(el('ref2-link').href, '../' + ref);
    assert(fs.existsSync(path.join(root, ref)), ref);
    const canvas = view.current.ctx.canvas;
    const code = ['SE', 'SW', 'NE', 'NW'][i];
    const paths = [...attachments.map(p => p.back), a.skeleton, ...attachments.map(p => p.sheet),
      ...attachments.map(p => p.effect)].filter(Boolean);
    if (a.partner) {
      if (a.partner.behind[code]) paths.unshift(a.partner.skeleton);
      else paths.push(a.partner.skeleton);
    }
    for (let f = 0; f < (a.frames || 4); f++) {
      el('scrub').handlers.input({ target: { value: String(f + 1) } });
      tick(0);
      assert.deepEqual(files(), paths.map(file => '../' + file));
      for (const {rect} of draws()) {
        assert.deepEqual(rect.slice(0, 4), [64 * f, 64 * (i % a.dirs), 64, 64]);
        const [, , , , x, y] = rect;
        assert(x >= 0 && x + 64 <= canvas.width && y >= 0 && y + 64 <= canvas.height, a.id);
      }
      samples++;
    }
  }
}
filter('legacy');
assert.equal(view.tiles.filter(t => t.visible).length, 15);
assert.equal(view.current.act.fps, 5);
assert.equal(view.current.act.frames, 4);
console.log(`${catalog.actions.length} catalog entries × 4 direction choices, including 15 legacy actions; ${samples} frame draws: OK`);

// Synthetic clips let us exercise controls independently of the real artwork.
const fixture = (category, frames, fps, playback) => ({
  category, id: category, label: category, enLabel: category, frames, fps, playback, dirs: 4,
  skeleton: 'a.png', ref2CardNE: 'a-ne.png', ref2CardSE: 'a-se.png', meta: 'meta.json', pivot: [32, 50],
  layout: ({ 4: '2x2', 6: '3x2', 8: '4x2', 12: '4x3' })[frames],
});
// Held props: all four layer combinations, even while paused or changing direction.
const held = (kind, label) => ({ ...fixture('held', 8, 6, 'loop'), id: kind, composite: `${kind}-full.png`,
  attachments: [{ kind, label, back: `${kind}-back.png`, sheet: `${kind}-front.png`, effect: `${kind}-fx.png` }] });
mount([held('map', '地图'), held('pack', '背包'), fixture('hit', 4, 10, 'hold')]);
filter('held');
assert.equal(view.tiles.filter(t => t.visible).length, 2);
assert.equal(el('filters').children[1].textContent, '持物 2');
assert.equal(el('composite').href, '../map-full.png');
assert(!el('layers').classes.has('hidden'));
dir(2);
el('prev').click(); tick(0);
assert(view.paused);
assert.deepEqual(files(), ['../map-back.png', '../a.png', '../map-front.png', '../map-fx.png']);
const bodyRect = draws()[1].rect;
assert.deepEqual(bodyRect.slice(0, 4), [448, 128, 64, 64]);
assert(bodyRect[4] === 0 && bodyRect[5] === 0);
assert.deepEqual(bodyRect.slice(6), [64, 64]);
for (const { rect } of draws()) assert.deepEqual(rect, bodyRect);
el('props').click(); tick(0);
assert.equal(el('props')['aria-pressed'], 'false');
assert.deepEqual(files(), ['../a.png', '../map-fx.png']);
el('effects').click(); tick(0);
assert.equal(el('effects')['aria-pressed'], 'false');
assert.deepEqual(files(), ['../a.png']);
el('props').click(); dir(3);
assert.deepEqual(files(), ['../map-back.png', '../a.png', '../map-front.png']);
assert.equal(view.current.frame, 7);
show('pack');
assert.equal(el('composite').href, '../pack-full.png');
assert.equal(el('effects')['aria-pressed'], 'true');
assert.deepEqual(files(), ['../pack-back.png', '../a.png', '../pack-front.png', '../pack-fx.png']);
show('map');
assert.equal(el('effects')['aria-pressed'], 'false');
filter('hit');
assert(el('layers').classes.has('hidden'));
assert.equal(el('composite').href, undefined);
console.log('Held category, four-layer composition, independent toggles and composite links: OK');

// Deliberate mixed rates and changing positive/negative offsets.
const offsets = [[-20, 4], [-14, 3], [5, -7], [6, 2], [1, 0], [0, 0]];
mount([
  { ...fixture('combat', 6, 10, 'once'), events: [{ frame: 4, name: 'contact' }] },
  fixture('hit', 4, 10, 'hold'), fixture('move', 8, 10, 'once'),
  { ...fixture('life', 12, 6, 'once'), attachments: [{ kind: 'rod', sheet: 'rod.png' }] },
  { ...fixture('social', 6, 6, 'hold'), partner: { skeleton: 'b.png', ref2CardNE: 'b-ne.png', ref2CardSE: 'b-se.png',
    offsets: { NE: offsets, SE: offsets, SW: offsets, NW: offsets }, behind: { NE: true, NW: true, SE: false, SW: false } } },
  fixture('mood', 12, 6, 'loop'),
]);
for (const tile of view.tiles) {
  filter(tile.act.category);
  assert.equal(view.current, tile);
  assert.equal(view.tiles.filter(t => t.visible).length, 1);
}
filter('all');
dir(0);
tick(0.5);
assert.deepEqual(Array.from(view.tiles, t => t.frame), [5, 3, 5, 3, 3, 3]);
tick(0.1);
assert(view.current.ended);
assert.equal(view.current.frame, 0);
assert.equal(el('meta').href, '../meta.json');
assert.match(el('panel-meta').textContent, /3×2/);
el('events').children[0].click();
tick(0.3);
assert(view.paused);
assert.equal(view.current.frame, 3);
key('ArrowLeft');
assert.equal(view.current.frame, 2);
key('ArrowRight');
assert.equal(view.current.frame, 3);
key(' ');
tick(0);
tick(0.1);
assert.equal(view.current.frame, 4);
el('replay').click();
tick(0);
assert.equal(view.current.frame, 0);
el('repeat').click();
tick(0.7);
assert.equal(view.current.frame, 1);
el('repeat').click();
el('speed').click();
tick(0.2);
assert.equal(view.current.frame, 2);
assert.equal(st.speed, 1);
assert.equal(st.frame, 0);
assert(st.playing);
show('mood');
tick(5);
assert.equal(view.current.frame, 3); // 5 s × 6 FPS × 0.5 speed, wrapped at 12
show('social');
dir(2);
assert.deepEqual(files(), ['../b.png', '../a.png']);
assert.equal(view.current.ctx.canvas.width, 90);
assert.equal(view.current.ctx.canvas.height, 75);
el('scrub').handlers.input({ target: { value: '3' } });
tick(0);
assert.equal(view.current.ctx.canvas.width, 90);
const [b, a] = draws().map(d => d.rect);
assert.deepEqual(b.slice(0, 4), [128, 128, 64, 64]);
assert.deepEqual([b[4] - a[4], b[5] - a[5]], [5, -7]);
pick('actrole', 'B'); tick(0);
assert.deepEqual(files(), ['../b.png']);
assert.equal(el('ref2-link').href, '../b-ne.png');
pick('actrole', 'A'); tick(0);
assert.deepEqual(files(), ['../a.png']);
pick('actrole', 'pair'); dir(1);
assert.deepEqual(files(), ['../a.png', '../b.png']);
show('life');
assert.equal(el('props').textContent, '鱼竿：开');
assert(el('effects').classes.has('hidden'));
assert(el('composite').classes.has('hidden'));
el('prev').click(); tick(0);
assert.deepEqual(files(), ['../a.png', '../rod.png']);
assert.deepEqual(draws()[0].rect, draws()[1].rect);
assert.equal(draws()[0].rect[0], 11 * 64);
el('props').click(); tick(0);
assert.deepEqual(files(), ['../a.png']);
pick('view', 'inspector');
assert(!byId('global-controls').classes.has('hidden'));
key('ArrowRight');
assert.equal(st.frame, 1);
assert.equal(view.current.frame, 11);
console.log('Filters, timing, modes, seeking, events, layers, partner depth, global controls: OK');
