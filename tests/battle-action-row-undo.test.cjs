// SG-TODO-037: the Undo button on applied Battle actions rows. DOM and HTTP are mocked.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../static/battle-action-row-undo.js'), 'utf8');
const tick = () => new Promise(resolve => setImmediate(resolve));

class Node {
    constructor(tag) { Object.assign(this, {tagName: tag.toUpperCase(), children: [], attributes: {}, listeners: {},
        dataset: {}, textContent: '', className: '', disabled: false, removed: false, id: ''}); }
    setAttribute(k, v) { this.attributes[k] = v; }
    getAttribute(k) { return this.attributes[k]; }
    addEventListener(name, fn) { this.listeners[name] = fn; }
    appendChild(x) { this.children.push(x); }
    append(...xs) { this.children.push(...xs); }
    remove() { this.removed = true; }
    querySelector(selector) {
        if (selector === '[data-row-undo]') return this.children.find(x => 'data-row-undo' in x.attributes && !x.removed) || null;
        if (selector === '.battle-action-applied-status') return this.children.find(x => x.className === selector.slice(1)) || null;
        return null;
    }
}

function setup(reply) {
    const notice = new Node('p'), calls = [], loads = [];
    const ctx = {document: {getElementById: id => (id === 'battleActionNotice' ? notice : null),
            createElement: tag => new Node(tag)},
        battleActionsApplying: false, latest: {statistics_token: 'new'}, battleStatisticsToken: 'old',
        request: async (url, options) => { calls.push({url, body: JSON.parse(options.body)}); return reply(); },
        load: async strict => { loads.push(strict); }};
    ctx.window = ctx;
    vm.createContext(ctx);
    vm.runInContext(code, ctx);
    const row = new Node('div');
    const status = new Node('span'); status.className = 'battle-action-applied-status'; status.textContent = 'Applied';
    row.appendChild(status);
    return {ctx, row, status, notice, calls, loads, attach: receipt => ctx.scryingBattleRowUndo.attach(row, receipt),
        button: () => row.children.find(x => x.tagName === 'BUTTON')};
}
const receipt = {undoable: true, token: 'tok', label: 'Damage 5 to Orc from Borin'};

test('an undoable row gets a labelled Undo button that undoes it once', async () => {
    const h = setup(() => ({undone: receipt.label}));
    h.attach(receipt);
    const button = h.button();
    assert.equal(button.textContent, 'Undo');
    assert.equal(button.getAttribute('aria-label'), 'Undo: Damage 5 to Orc from Borin');
    assert.ok('data-row-undo' in button.attributes);
    await button.listeners.click(); await tick();
    assert.deepEqual(h.calls, [{url: '/api/battle/actions/undo', body: {token: 'tok'}}]);
    assert.equal(h.row.dataset.undone, 'true');
    assert.equal(h.status.textContent, 'Undone');
    assert.equal(button.removed, true);
    assert.equal(h.notice.textContent, 'Undid Damage 5 to Orc from Borin.');
    assert.deepEqual(h.loads, [true]);
    assert.equal(h.ctx.battleStatisticsToken, 'new');
    h.attach(receipt);
    assert.equal(h.row.children.filter(x => x.tagName === 'BUTTON' && !x.removed).length, 1);
});

test('a row that changed other creatures gets a disabled button with the reason', () => {
    const h = setup(() => ({}));
    h.attach({undoable: false, label: 'Damage 20 to Cleric from Orc', reason: 'This row also changed other creatures.'});
    const button = h.button(), note = h.row.children.find(x => x.tagName === 'SPAN' && x !== h.status);
    assert.equal(button.disabled, true);
    assert.equal(note.textContent, 'This row also changed other creatures.');
    assert.equal(button.getAttribute('aria-describedby'), note.id);
    h.attach(undefined);
    assert.equal(h.row.children.filter(x => x.tagName === 'BUTTON').length, 1);
});

test('a refused undo is reported and can be retried; a gone row cannot', async () => {
    let status = 409;
    const h = setup(() => { const e = new Error('Orc changed after this row was applied.'); e.status = status; throw e; });
    h.attach(receipt);
    await h.button().listeners.click(); await tick();
    assert.equal(h.notice.textContent, 'Undo failed: Orc changed after this row was applied.');
    assert.equal(h.button().disabled, false);
    assert.equal(h.status.textContent, 'Applied');
    status = 410;
    await h.button().listeners.click(); await tick();
    assert.equal(h.button().disabled, true);
});

test('Undo does nothing while Apply is running or another undo is busy', async () => {
    let release;
    const h = setup(() => new Promise(resolve => { release = resolve; }));
    h.attach(receipt);
    h.ctx.battleActionsApplying = true;
    await h.button().listeners.click();
    assert.equal(h.calls.length, 0);
    h.ctx.battleActionsApplying = false;
    const first = h.button().listeners.click(); await tick();
    await h.button().listeners.click();
    assert.equal(h.calls.length, 1);
    release({}); await first;
});
