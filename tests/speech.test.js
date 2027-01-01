const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const filename = path.join(__dirname, '../static/js/sight_words.js');
const source = fs.readFileSync(filename, 'utf8');

function page(tab = new Map()) {
  const spoken = [];
  const canceled = [];
  const lifecycle = {};
  const control = (word, description) => ({
    dataset: { word, description },
    setAttribute(key, value) { this[key] = value; },
    addEventListener(event, callback) { this[event] = callback; },
  });
  const toggle = control();
  const status = {};
  const apple = control('apple', 'An apple grows on a tree.');
  const rain = control('rain', 'Rain falls from clouds.');
  const document = {
    querySelector: selector => ({ '#sound-toggle': toggle, '#sound-status': status })[selector],
    querySelectorAll: () => [apple, rain],
  };
  const window = {
    addEventListener(event, callback) { lifecycle[event] = callback; },
    sessionStorage: { getItem: key => tab.get(key), setItem: (key, value) => tab.set(key, value) },
    SpeechSynthesisUtterance: class {
      constructor(text) { this.text = text; }
    },
    speechSynthesis: {
      speak(message) {
        spoken.push(message);
        message.onstart();
      },
      cancel() {
        const last = spoken[spoken.length - 1];
        canceled.push(last);
        last.onerror({ error: 'canceled' });
      },
    },
  };
  vm.runInNewContext(source, { document, window }, { filename });
  return { toggle, status, apple, rain, spoken, canceled, lifecycle, window };
}

test('starts silent, then speaks the chosen word and its description', () => {
  const { toggle, apple, spoken, status } = page();
  apple.click();
  assert.equal(spoken.length, 0);
  toggle.click();
  apple.click();
  assert.equal(spoken[0].text, 'apple. An apple grows on a tree.');
  spoken[0].onend();
  assert.match(status.textContent, /another word/);
});

test('switching cards and muting invalidate all late callbacks', () => {
  const { toggle, apple, rain, spoken, canceled, status } = page();
  toggle.click();
  apple.click();
  rain.click();
  assert.deepEqual(canceled, [spoken[0]]);
  spoken[0].onstart();
  spoken[0].onend();
  spoken[0].onerror({ error: 'audio-busy' });
  assert.equal(status.textContent, 'Reading rain.');
  toggle.click();
  assert.deepEqual(canceled, spoken);
  spoken[1].onerror({ error: 'interrupted' });
  assert.equal(status.textContent, 'Sound is off.');
});

test('only genuine errors report a failure', () => {
  const { toggle, apple, spoken, status } = page();
  toggle.click();
  for (const error of ['canceled', 'interrupted', 'audio-busy']) {
    apple.click();
    spoken[spoken.length - 1].onerror({ error });
    assert.equal(status.textContent.includes('could not play'), error === 'audio-busy');
  }
});

test('preference follows the tab through navigation and cached history', () => {
  const tab = new Map();
  const first = page(tab);
  first.toggle.click();
  first.apple.click();
  first.lifecycle.pagehide();
  assert.equal(first.canceled.length, 1);
  const second = page(tab);
  assert.equal(second.toggle['aria-pressed'], 'true');
  assert.equal(page().toggle['aria-pressed'], 'false');
  second.toggle.click();
  first.lifecycle.pageshow({ persisted: true });
  assert.equal(first.toggle['aria-pressed'], 'false');
});

test('blocked storage still allows sound and unsupported speech gives feedback', () => {
  const { toggle, apple, spoken, status, window } = page(null);
  toggle.click();
  apple.click();
  assert.equal(spoken.length, 1);
  spoken[0].onend();
  delete window.SpeechSynthesisUtterance;
  apple.click();
  assert.match(status.textContent, /not available/);
});
