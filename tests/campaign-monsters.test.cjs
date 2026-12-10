// Campaign Setup: List campaign monsters (dialog, Show statblock) and Export monsters (Markdown).
// DOM, statblock API and feedback are mocked; static/campaign-monsters.js runs in a VM.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../static/campaign-monsters.js'), 'utf8');
const flush = () => new Promise(resolve => setImmediate(resolve));

class Node {
    constructor(tag) {
        Object.assign(this, {tagName: String(tag).toUpperCase(), children: [], attributes: {}, listeners: {},
            textContent: '', className: '', disabled: false, open: false, isConnected: false, clicks: 0});
    }
    append(...items) { for (const item of items) { this.children.push(item); if (item instanceof Node) item.isConnected = this.isConnected; } }
    setAttribute(key, value) { this.attributes[key] = value; }
    getAttribute(key) { return this.attributes[key]; }
    addEventListener(name, fn) { this.listeners[name] = fn; }
    showModal() { this.open = true; }
    close() { this.open = false; }
    remove() { this.isConnected = false; this.removed = true; }
    focus() { this.focused = true; }
    click() { this.clicks++; }
    all() { return [this, ...this.children.filter(c => c instanceof Node).flatMap(c => c.all())]; }
    text() { return [this.textContent, ...this.children.map(c => (c instanceof Node ? c.text() : String(c)))].join(''); }
}

function setup({list, statblock, markdown}) {
    const buttons = {listCampaignMonsters: new Node('button'), exportCampaignMonsters: new Node('button'),
        campaignNotification: new Node('p')};
    const body = new Node('body'); body.isConnected = true;
    const h = {calls: [], records: [], resolved: [], dialogs: [], links: [], urls: [], renders: []};
    const element = (tag, props = {}, children = []) => {
        const node = new Node(tag);
        for (const [key, value] of Object.entries(props)) {
            if (value === null || value === undefined || value === false) continue;
            if (key === 'text') node.textContent = value;
            else if (key === 'className') node.className = value;
            else node.setAttribute(key, value);
        }
        node.append(...children.filter(Boolean));
        if (tag === 'dialog') h.dialogs.push(node);
        return node;
    };
    class StatblockError extends Error {
        constructor(status, body) { super(body?.message || `Request failed with HTTP ${status}`); this.status = status; }
    }
    const document = {readyState: 'complete', body, activeElement: buttons.listCampaignMonsters,
        getElementById: id => buttons[id] || null,
        createElement: tag => { const node = new Node(tag); h.links.push(node); return node; },
        addEventListener() {}};
    body.append = function (...items) { Node.prototype.append.call(this, ...items); for (const item of items) item.isConnected = true; };
    const window = {
        scryingStatblockImport: {element, StatblockError, api: async url => {
            h.calls.push(url);
            if (url === '/api/statblocks/campaign-monsters') return list();
            return statblock(url);
        }},
        ScryingStatblock: {render: (snapshot, live, options) => { h.renders.push({snapshot, live, options}); return new Node('article'); }},
        scryingAdminFeedback: {
            begin: spec => ({...spec}),
            publish: (ticket, record) => h.records.push({...record, operation: ticket.operation}),
            resolve: ticket => h.resolved.push(ticket.operation),
        },
    };
    const context = {window, document, URLSearchParams, setTimeout: () => 0,
        URL: {createObjectURL: blob => { h.urls.push(blob); return 'blob:md'; }, revokeObjectURL() {}},
        fetch: async (url, options) => { h.calls.push(url); h.fetchOptions = options; return markdown(); }};
    vm.createContext(context);
    vm.runInContext(code, context, {filename: 'static/campaign-monsters.js'});
    return Object.assign(h, {buttons, api: window.scryingCampaignMonsters,
        click: async id => { await buttons[id].listeners.click(); await flush(); }});
}

const data = {campaign_id: '1', campaign_name: 'Lost Mine', rooms: [
    {setup: null, label: 'Current encounter (not saved as a setup)', active: true, monsters: []},
    {setup: 'Cave', label: 'Cave', active: true, monsters: [
        {monster_id: 'm', name: 'Goblin', species: 'Goblin', hp: 3, max_hp: 7, ac: 15, statblock: 'available'},
        {monster_id: 'n', name: 'Wolf', species: null, hp: 11, max_hp: 11, ac: 13, statblock: 'missing'}]},
    {setup: 'Crypt', label: 'Crypt', active: false, monsters: [
        {monster_id: 'x', name: 'Ghoul', species: 'Ghoul', hp: 22, max_hp: 22, ac: 12, statblock: 'partial'}]}]};

test('the list shows every room with name, species, HP, AC and a statblock button', async () => {
    const h = setup({list: () => data, statblock: () => ({})});
    await h.click('listCampaignMonsters');
    const dialog = h.dialogs[0];
    assert.equal(dialog.open, true);
    assert.equal(dialog.getAttribute('aria-label'), 'Campaign monsters — Lost Mine');
    assert.match(dialog.text(), /3 monster\(s\) in 2 room\(s\)\./);
    const rows = dialog.all().filter(node => node.tagName === 'TR').slice(1).map(row =>
        row.children.map(cell => cell.text()));
    assert.deepEqual(rows, [
        ['Cave (active)', 'Goblin', 'Goblin', '3 / 7', '15', 'Show statblock'],
        ['Cave (active)', 'Wolf', '—', '11 / 11', '13', 'No statblock'],
        ['Crypt', 'Ghoul', 'Ghoul', '22 / 22', '12', 'Show statblock (partial)']]);
    assert.deepEqual(dialog.all().filter(n => n.tagName === 'TH').slice(0, 6).map(n => n.textContent),
        ['Room', 'Name', 'Species', 'HP', 'AC', 'Statblock']);
    assert.deepEqual(h.resolved, ['campaign-monsters.list']);
    assert.equal(h.buttons.listCampaignMonsters.disabled, false);
});

test('Show statblock opens the statblock of that room and monster with live values', async () => {
    const live = {name: 'Ghoul', species: 'Ghoul', ac: 12, hp: 22, max_hp: 22, initiative_bonus: 2};
    const h = setup({list: () => data, statblock: () => ({live, statblock: {source_label: '5e.tools MM'}})});
    await h.click('listCampaignMonsters');
    const button = h.dialogs[0].all().find(node => node.tagName === 'BUTTON' && node.textContent === 'Show statblock (partial)');
    assert.equal(button.getAttribute('aria-label'), 'Show statblock (partial): Ghoul (Crypt)');
    await button.listeners.click(); await flush();
    assert.equal(h.calls.at(-1), '/api/statblocks/campaign-monsters/statblock?setup=Crypt&monster_id=x');
    assert.equal(h.dialogs.length, 2);
    assert.equal(h.dialogs[1].getAttribute('aria-label'), 'Statblock: Ghoul');
    assert.match(h.dialogs[1].text(), /Crypt — 5e\.tools MM\./);
    assert.deepEqual(h.renders[0].live, live);
    assert.equal(h.renders[0].options.prefix, 'campaign-x-');
    assert.equal(h.dialogs[0].open, true);
});

test('a monster of the unsaved encounter is requested without a setup', async () => {
    const unsaved = {rooms: [{setup: null, label: 'Current encounter (not saved as a setup)', active: true,
        monsters: [{monster_id: 'm', name: 'Goblin', hp: 7, max_hp: 7, ac: 15, statblock: 'available'}]}]};
    const h = setup({list: () => unsaved, statblock: () => ({live: {}})});
    await h.click('listCampaignMonsters');
    const button = h.dialogs[0].all().find(node => node.textContent === 'Show statblock');
    await button.listeners.click(); await flush();
    assert.equal(h.calls.at(-1), '/api/statblocks/campaign-monsters/statblock?monster_id=m');
    assert.match(h.dialogs[1].text(), /This monster has no statblock\./);
});

test('an empty campaign and a refused list', async () => {
    const empty = setup({list: () => ({rooms: []}), statblock: () => ({})});
    await empty.click('listCampaignMonsters');
    assert.match(empty.dialogs[0].text(), /No monsters in this campaign\./);
    const refused = setup({list: () => { throw new Error('Statblocks require a regular admin account.'); }, statblock: () => ({})});
    await refused.click('listCampaignMonsters');
    assert.equal(refused.dialogs.length, 0);
    assert.deepEqual(refused.records, [{severity: 'error', operation: 'campaign-monsters.list',
        text: 'Campaign monsters could not be listed: Statblocks require a regular admin account.'}]);
});

test('export downloads the Markdown file under the server name', async () => {
    const h = setup({list: () => data, statblock: () => ({}), markdown: () => ({ok: true, status: 200,
        headers: {get: name => (name === 'Content-Disposition' ? 'attachment; filename="lost-mine-monsters.md"' : null)},
        blob: async () => '# Lost Mine'})});
    await h.click('exportCampaignMonsters');
    assert.equal(h.calls.at(-1), '/api/statblocks/campaign-monsters/markdown');
    assert.equal(h.fetchOptions.cache, 'no-store');
    const link = h.links.find(node => node.tagName === 'A');
    assert.deepEqual([link.href, link.download, link.clicks, link.removed], ['blob:md', 'lost-mine-monsters.md', 1, true]);
    assert.deepEqual(h.urls, ['# Lost Mine']);
    assert.deepEqual(h.resolved, ['campaign-monsters.export']);
    assert.equal(h.buttons.exportCampaignMonsters.disabled, false);
});

test('a refused export or lost connection is shown in Campaign Setup', async () => {
    const refused = setup({list: () => data, statblock: () => ({}), markdown: () => ({ok: false, status: 403,
        json: async () => ({message: 'This campaign is not assigned to your admin account.'})})});
    await refused.click('exportCampaignMonsters');
    assert.deepEqual(refused.records, [{severity: 'error', operation: 'campaign-monsters.export',
        text: 'Export failed: This campaign is not assigned to your admin account.'}]);
    assert.equal(refused.links.filter(node => node.tagName === 'A').length, 0);
    const lost = setup({list: () => data, statblock: () => ({}), markdown: () => { throw new TypeError('Failed to fetch'); }});
    await lost.click('exportCampaignMonsters');
    assert.equal(lost.records[0].text, 'Export failed: Connection to the server was lost.');
});
