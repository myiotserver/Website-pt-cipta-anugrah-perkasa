const vm = require('node:vm');
const fs = require('node:fs');
const assert = require('node:assert/strict');
const code = fs.readFileSync('script.js', 'utf8');
function element(attrs = {}) {
  const listeners = {};
  return {
    attrs, listeners, dataset: {},
    getAttribute: key => attrs[key],
    setAttribute: (key, value) => { attrs[key] = value; },
    addEventListener: (type, callback) => { listeners[type] = callback; },
    classList: { toggle(name, active) { this[name] = active; }, remove(name) { this[name] = false; } },
  };
}
function run({ lang = 'id', saved = null, blocked = false, hash = '#produk' } = {}) {
  let stored = saved, redirected = null;
  const menu = element({ 'aria-expanded': 'false' });
  const nav = element(); const navLink = element();
  nav.querySelectorAll = () => [navLink];
  const id = element(); id.href = 'http://localhost:4173/index.html'; id.dataset.language = 'id';
  const en = element(); en.href = 'http://localhost:4173/en/index.html'; en.dataset.language = 'en';
  const year = {};
  const nodes = { '.menu-toggle': menu, '#main-nav': nav, '[data-language="en"]': en, '#year': year };
  const events = {};
  const context = {
    URL, Date,
    document: { documentElement: { lang }, querySelector: key => nodes[key], querySelectorAll: () => [id, en] },
    window: { location: { search: '?campaign=cap', hash, replace: url => { redirected = url; } }, addEventListener: (type, fn) => { events[type] = fn; } },
    localStorage: {
      getItem() { if (blocked) throw new Error('blocked'); return stored; },
      setItem(key, value) { if (blocked) throw new Error('blocked'); assert.equal(key, 'cap-language'); stored = value; },
    },
  };
  vm.runInNewContext(code, context);
  return { menu, nav, navLink, id, en, year, events, stored: () => stored, redirect: () => redirected };
}
let page = run();
assert.equal(page.stored(), 'id');
assert.equal(page.redirect(), null);
assert.equal(page.en.href, 'http://localhost:4173/en/index.html?campaign=cap#produk');
page.en.listeners.click(); assert.equal(page.stored(), 'en');
page.menu.listeners.click(); assert.equal(page.menu.attrs['aria-label'], 'Tutup menu');
assert.equal(page.menu.attrs['aria-expanded'], 'true');
page.navLink.listeners.click(); assert.equal(page.menu.attrs['aria-label'], 'Buka menu');
assert.equal(page.nav.classList['is-open'], false);
page = run({ saved: 'en' }); assert.equal(page.redirect(), page.en.href);
page = run({ lang: 'en', saved: 'id' }); assert.equal(page.redirect(), null); assert.equal(page.stored(), 'en');
page.menu.listeners.click(); assert.equal(page.menu.attrs['aria-label'], 'Close menu');
page.events.pageshow(); assert.equal(page.menu.attrs['aria-label'], 'Open menu');
page.id.listeners.click(); assert.equal(page.stored(), 'id');
page = run({ blocked: true }); page.en.listeners.click(); assert.equal(page.redirect(), null);
assert.equal(page.year.textContent, new Date().getFullYear());
page = run({ saved: 'invalid' }); assert.equal(page.redirect(), null); assert.equal(page.stored(), 'id');
console.log('PASS: ID/EN selection, persistence, explicit English URL, query/hash preservation, blocked storage, mobile menu labels and restored-page state.');
