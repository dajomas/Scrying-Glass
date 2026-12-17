/* SG-TODO-043/044: Campaign insights, a modal on the Admin page opened from Campaign Setup.
 * Five views drawn as SVG cards (campaign recap, session awards, party performance, encounter
 * report, foes defeated and XP). Each card downloads as a PNG. While the modal is open, the card it
 * shows is uploaded as that same PNG and every Client Display of the campaign shows it full screen;
 * changing view, session or encounter updates it, and closing the modal takes it off.
 * Data: /api/campaigns/<id>/insights (campaign owner). All text goes in via textContent.
 */
(() => {
    'use strict';
    const NS = 'http://www.w3.org/2000/svg';
    const W = 1200, PAD = 48;
    const C = {bg: '#0F1524', panel: '#151C2E', line: '#26304A', text: '#E8ECF4', muted: '#9AA6BF', accent: '#F0B64A',
        hit: '#5B9BF0', miss: '#F08A4B', party: '#5B9BF0', foes: '#E5534B'};
    const HERO = ['#5B9BF0', '#F0B64A', '#57C785', '#C77DFF', '#F08A4B', '#4DD0E1', '#F06292', '#AED581'];
    const SANS = 'Inter, "Segoe UI", system-ui, -apple-system, sans-serif';
    const SERIF = 'Georgia, "Times New Roman", serif';
    const VIEWS = ['recap', 'awards', 'party', 'encounter', 'foes'];
    const $ = id => document.getElementById(id);
    const number = value => typeof value === 'number' ? value.toLocaleString('en-US') : '–';
    const percent = rate => typeof rate === 'number' ? `${Math.round(rate * 100)}%` : '–';
    const plural = (count, word) => `${number(count)} ${word}${count === 1 ? '' : 's'}`;
    let data = null;

    function dateLabel(session) {
        if (!session) return 'Unknown date';
        const date = new Date(`${session}T12:00:00`);
        return Number.isNaN(date.getTime()) ? session
            : date.toLocaleDateString('en-US', {year: 'numeric', month: 'short', day: 'numeric'});
    }
    const sessionNumber = session => (data?.sessions || []).indexOf(session) + 1;
    const sessionLabel = session => sessionNumber(session) > 0 ? `Session ${sessionNumber(session)}` : dateLabel(session);
    function sessionsSpan(sessions) {
        const numbers = sessions.map(sessionNumber).filter(value => value > 0);
        if (!numbers.length) return 'No sessions yet';
        const low = Math.min(...numbers), high = Math.max(...numbers);
        return low === high ? `Session ${low}` : `Sessions ${low}–${high}`;
    }
    const setupLabel = setup => setup ? (data?.setup_display_names?.[setup] || setup) : 'Unsaved encounter';
    const heroColor = id => HERO[Math.max(0, (data?.heroes || []).findIndex(hero => hero.id === id)) % HERO.length];

    /* ---- SVG card builder -------------------------------------------------------------- */

    function element(tag, attrs = {}, text) {
        const node = document.createElementNS(NS, tag);
        for (const [key, value] of Object.entries(attrs)) if (value !== undefined && value !== null) node.setAttribute(key, String(value));
        if (text !== undefined) node.textContent = String(text);
        return node;
    }

    /* Text is measured with a canvas in the card's own fonts, so long names fit their space. */
    let measurer = null;
    function measure(text, size, weight = 400, font = SANS) {
        measurer ||= document.createElement('canvas').getContext('2d');
        if (!measurer) return String(text).length * size * 0.55;
        measurer.font = `${weight} ${size}px ${font}`;
        return measurer.measureText(String(text)).width;
    }

    /* The text, shortened with an ellipsis when it is wider than `width`. */
    function fit(text, width, size, weight = 400, font = SANS) {
        let value = String(text);
        if (measure(value, size, weight, font) <= width) return value;
        while (value.length > 1 && measure(`${value}…`, size, weight, font) > width) value = value.slice(0, -1);
        return `${value.trimEnd()}…`;
    }

    function wrap(text, width, size, weight = 400) {
        const lines = [];
        let line = '';
        for (const word of String(text).split(/\s+/).filter(Boolean)) {
            const next = line ? `${line} ${word}` : word;
            if (line && measure(next, size, weight) > width) { lines.push(line); line = word; }
            else line = next;
        }
        if (line) lines.push(line);
        return lines.length ? lines.map(value => fit(value, width, size, weight)) : [''];
    }

    class Card {
        constructor(label) { this.label = label; this.nodes = []; this.y = PAD; }
        add(node) { this.nodes.push(node); return node; }
        /* With `max`, text wider than that many pixels is shortened; the full text stays in a tooltip. */
        text(x, y, value, {size = 18, weight = 400, color = C.text, anchor = 'start', font = SANS, spacing, max} = {}) {
            const full = String(value);
            const shown = max ? fit(full, max, size, weight, font) : full;
            const node = this.add(element('text', {x, y, fill: color, 'font-size': size, 'font-weight': weight, 'font-family': font,
                'text-anchor': anchor, 'letter-spacing': spacing}, shown));
            if (shown !== full) node.append(element('title', {}, full));
            return node;
        }
        lines(x, value, width, {size = 18, color = C.text, weight = 400, gap = 1.4} = {}) {
            for (const line of wrap(value, width, size)) {
                this.y += size * gap;
                this.text(x, this.y, line, {size, color, weight});
            }
        }
        rect(x, y, width, height, fill, radius = 14, stroke) {
            return this.add(element('rect', {x, y, width: Math.max(0, width), height: Math.max(0, height), rx: radius, fill,
                stroke, 'stroke-width': stroke ? 1 : undefined}));
        }
        header(eyebrow, title, subtitle) {
            this.y += 14;
            this.text(PAD, this.y, eyebrow.toUpperCase(), {size: 15, weight: 600, color: C.accent, spacing: 2, max: (W - 2 * PAD) * 0.8});
            this.y += 54;
            this.text(PAD, this.y, title, {size: 44, weight: 700, font: SERIF, max: W - 2 * PAD});
            if (subtitle) { this.y += 34; this.text(PAD, this.y, subtitle, {size: 19, color: C.muted, max: W - 2 * PAD}); }
            this.y += 30;
        }
        section(title) {
            this.y += 56;
            this.text(PAD, this.y, title, {size: 22, weight: 700, color: C.accent, font: SERIF});
            this.y += 10;
        }
        tiles(items, columns = 3) {
            const gap = 16, width = (W - 2 * PAD - gap * (columns - 1)) / columns, height = 150;
            items.forEach((item, index) => {
                const x = PAD + (index % columns) * (width + gap), y = this.y + Math.floor(index / columns) * (height + gap);
                this.rect(x, y, width, height, C.panel, 14, C.line);
                this.text(x + 22, y + 36, item.label, {size: 17, weight: 600, color: C.muted, max: width - 44});
                this.text(x + 22, y + 88, item.value, {size: item.value.length > 12 ? 30 : 44, weight: 700, max: width - 44});
                const notes = wrap(item.note || '', width - 44, 15).slice(0, 2);
                notes.forEach((line, row) => this.text(x + 22, y + 116 + row * 19, line, {size: 15, color: C.muted}));
            });
            this.y += Math.ceil(items.length / columns) * (height + gap) - gap;
        }
        /* Column labels may hold a line break ("Damage\ndealt"); the header row grows to fit. */
        table(columns, rows, {rowHeight = 46, footer} = {}) {
            const total = columns.reduce((sum, column) => sum + column.width, 0);
            const scale = (W - 2 * PAD) / total;
            const headerLines = Math.max(...columns.map(column => column.label.split('\n').length));
            const head = rowHeight + (headerLines - 1) * 20;
            const height = head + rowHeight * (rows.length + (footer ? 1 : 0));
            this.y += 20;
            this.rect(PAD, this.y, W - 2 * PAD, height, C.panel, 14, C.line);
            const cells = (values, y, {weight = 400, color = C.text, size = 17, lines = 1} = {}) => {
                let x = PAD;
                columns.forEach((column, index) => {
                    const width = column.width * scale;
                    const left = column.align === 'left';
                    String(values[index] ?? '').split('\n').forEach((line, row, all) => {
                        const offset = (lines - all.length) * 20 + row * 20;
                        this.text(left ? x + 18 : x + width - 18, y + rowHeight * 0.62 + offset, line,
                            {size, weight: index === 0 && !column.plain && weight === 400 ? 600 : weight,
                                color: values.colors?.[index] || color, anchor: left ? 'start' : 'end', max: width - 20});
                    });
                    x += width;
                });
            };
            cells(columns.map(column => column.label), this.y, {weight: 600, color: C.muted, size: 16, lines: headerLines});
            rows.forEach((row, index) => {
                const y = this.y + head + rowHeight * index;
                this.add(element('line', {x1: PAD + 12, x2: W - PAD - 12, y1: y, y2: y, stroke: C.line}));
                cells(row, y);
            });
            if (footer) {
                const y = this.y + head + rowHeight * rows.length;
                this.add(element('line', {x1: PAD + 12, x2: W - PAD - 12, y1: y, y2: y, stroke: C.line}));
                cells(footer, y, {weight: 700});
            }
            this.y += height;
        }
        legend(items) {
            this.y += 30;
            let x = PAD;
            for (const item of items) {
                if (x > PAD && x + 24 + measure(item.label, 16) > W - PAD) { this.y += 26; x = PAD; }
                this.rect(x, this.y - 13, 16, 16, item.color, 4);
                this.text(x + 24, this.y, item.label, {size: 16, color: C.muted, max: W - 2 * PAD - 24});
                x += 48 + measure(item.label, 16);
            }
        }
        empty(text) { this.y += 34; this.text(PAD, this.y, text, {size: 18, color: C.muted}); }
        finish(summary) {
            this.y += 40;
            this.text(PAD, this.y, `Generated from the campaign’s activity logs in Scrying Glass · ${data.campaign_name || ''}`,
                {size: 14, color: C.muted});
            this.y += PAD;
            const svg = element('svg', {xmlns: NS, viewBox: `0 0 ${W} ${Math.ceil(this.y)}`, width: W, height: Math.ceil(this.y),
                role: 'img', 'aria-label': `${this.label}. ${summary}`});
            svg.append(element('title', {}, this.label), element('desc', {}, summary),
                element('rect', {width: W, height: Math.ceil(this.y), fill: C.bg}), ...this.nodes);
            return svg;
        }
    }

    /* Bar fill patterns in a colour: 'critical' vertical stripes, 'miss' cross-hatching. Returns the id. */
    function pattern(defs, kind, key, color) {
        const id = `party-${kind}-${key}`;
        if (kind === 'critical') {
            const node = element('pattern', {id, width: 7, height: 8, patternUnits: 'userSpaceOnUse'});
            node.append(element('rect', {width: 7, height: 8, fill: color}),
                element('rect', {x: 4, width: 3, height: 8, fill: C.bg, 'fill-opacity': 0.55}));
            defs.append(node);
        } else {
            const node = element('pattern', {id, width: 8, height: 8, patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)'});
            node.append(element('rect', {width: 8, height: 8, fill: color, 'fill-opacity': 0.2}),
                element('rect', {width: 2, height: 8, fill: color, 'fill-opacity': 0.9}),
                element('rect', {width: 8, height: 2, fill: color, 'fill-opacity': 0.9}));
            defs.append(node);
        }
        return id;
    }

    /* A round upper bound for a chart axis: 10, 20, 25, 50, 100, 200, 250, 500, … */
    function niceMax(value) {
        const power = 10 ** Math.floor(Math.log10(Math.max(1, value)));
        return [1, 2, 2.5, 5, 10].map(step => step * power).find(step => step >= value) || 10 * power;
    }

    function axis(card, top, height, max, ticks = 5) {
        for (let index = 0; index <= ticks; index += 1) {
            const value = Math.round(max * index / ticks), y = top + height - height * index / ticks;
            card.add(element('line', {x1: PAD + 60, x2: W - PAD, y1: y, y2: y, stroke: C.line}));
            card.text(PAD + 50, y + 5, number(value), {size: 14, color: C.muted, anchor: 'end'});
        }
    }

    /* ---- Views ------------------------------------------------------------------------- */

    function recapCard() {
        const recap = data.recap;
        const card = new Card('Campaign recap');
        card.header('Scrying Glass · Campaign recap', data.campaign_name || 'Campaign',
            `${sessionsSpan(recap.sessions)} · ${plural(recap.encounters, 'encounter')} · ${plural(recap.heroes, 'hero')}`
                .replace('heros', 'heroes'));
        const big = recap.biggest;
        card.tiles([
            {label: 'Damage dealt', value: number(recap.dealt), note: 'by the party'},
            {label: 'Foes defeated', value: number(recap.foes), note: `${number(recap.xp)} XP earned`},
            {label: 'Healing', value: number(recap.healing), note: 'HP healed by the party'},
            {label: 'Hit rate', value: percent(recap.hit_rate),
                note: `${plural(recap.hits, 'hit')} (${number(recap.critical)} critical) · ${plural(recap.misses, 'miss')}`.replace('misss', 'misses')},
            {label: 'Times downed', value: number(recap.downed), note: `${plural(recap.lost, 'hero')} lost`.replace('heros', 'heroes')},
            {label: 'Biggest hit', value: big ? number(big.amount) : '–',
                note: big ? `${big.hero} → ${big.target}${big.critical ? ', critical' : ''}` : 'no hits logged yet'},
        ]);
        if (recap.share.length) {
            card.section('Share of party damage');
            card.y += 10;
            let x = PAD;
            for (const hero of recap.share) {
                const width = (W - 2 * PAD) * hero.share;
                card.rect(x, card.y, width, 30, heroColor(hero.id), 6);
                x += width;
            }
            card.y += 30;
            card.legend(recap.share.map(hero => ({color: heroColor(hero.id), label: `${hero.name} ${percent(hero.share)}`})));
        }
        const call = recap.closest_call;
        if (call) {
            card.section('Closest call');
            const failures = call.failures === 1 ? 'one failed death save' : `${call.failures === 2 ? 'two' : number(call.failures)} failed death saves`;
            card.y -= 4;
            card.lines(PAD, `${call.hero} held on at 0 HP with ${failures}${call.rescuer ? `, until ${call.rescuer}’s healing landed` : ''}.`,
                W - 2 * PAD, {size: 22});
            card.lines(PAD, `${sessionLabel(call.session)} · ${setupLabel(call.setup)}${call.round ? ` · round ${call.round}` : ''}`,
                W - 2 * PAD, {size: 16, color: C.muted});
        }
        return card.finish(`${number(recap.dealt)} damage dealt, ${number(recap.foes)} foes defeated for ${number(recap.xp)} XP, ` +
            `hit rate ${percent(recap.hit_rate)}, ${number(recap.downed)} times downed.`);
    }

    function awardsCard(session) {
        const awards = session ? data.per_session[session]?.awards : data.awards;
        const card = new Card('Session awards');
        card.header(`${data.campaign_name || ''} · ${session ? `${sessionLabel(session)} · ${dateLabel(session)}` : 'All sessions'}`, 'Hall of Fame');
        const blow = awards?.heaviest, medic = awards?.medic, shooter = awards?.sharpshooter, cursed = awards?.cursed;
        const tiles = [
            ['Heaviest blow', blow?.hero, blow && `${number(blow.amount)} damage`,
                blow && `${blow.critical ? 'A critical hit' : 'A hit'} on ${blow.target}${blow.round ? ` in round ${blow.round}` : ''} of ${sessionLabel(blow.session)}.`],
            ['Field medic', medic?.hero, medic && `${number(medic.healing)} HP healed`,
                medic && (medic.raised ? `Brought ${plural(medic.raised, 'ally')} back on their feet.`.replace('allys', 'allies') : 'Kept the party standing.')],
            ['Sharpshooter', shooter?.hero, shooter && `${percent(shooter.hit_rate)} hit rate`,
                shooter && `${plural(shooter.hits, 'hit')} out of ${plural(shooter.attacks, 'attack')}, misses counted from the Miss action.`],
            ['Cursed dice', cursed?.hero, cursed && `${number(cursed.misses)} misses in a row`,
                cursed && 'The longest unbroken run of misses.'],
        ];
        const gap = 16, width = (W - 2 * PAD - gap) / 2, height = 230;
        tiles.forEach(([title, hero, value, note], index) => {
            const x = PAD + (index % 2) * (width + gap), y = card.y + Math.floor(index / 2) * (height + gap);
            card.rect(x, y, width, height, C.panel, 14, C.line);
            card.text(x + 26, y + 40, title.toUpperCase(), {size: 15, weight: 600, color: C.accent, spacing: 2});
            card.text(x + 26, y + 88, hero || 'Nobody yet', {size: 34, weight: 700, font: SERIF, color: hero ? C.text : C.muted, max: width - 52});
            if (value) card.text(x + 26, y + 130, value, {size: 26, weight: 700, max: width - 52});
            wrap(note || (hero ? '' : 'Not enough log entries for this award.'), width - 52, 16).slice(0, 3)
                .forEach((line, row) => card.text(x + 26, y + 166 + row * 21, line, {size: 16, color: C.muted}));
        });
        card.y += 2 * height + gap;
        return card.finish(tiles.map(([title, hero, value]) => `${title}: ${hero ? `${hero}, ${value}` : 'nobody yet'}`).join('. ') + '.');
    }

    function partyCard(session) {
        const rows = session ? data.per_session[session]?.party || [] : data.party;
        const card = new Card('Party performance');
        card.header(`${data.campaign_name || ''} · ${session ? `${sessionLabel(session)} · ${dateLabel(session)}` : sessionsSpan(data.sessions)}`,
            'Party performance');
        // Data columns take 800 of the 1104 px; the hero column gets what its longest name needs, up to the rest.
        const nameWidth = Math.min(W - 2 * PAD - 800, Math.max(150, ...rows.map(row => measure(row.name, 17, 600) + 40)));
        if (!rows.length) card.empty('No heroes in this campaign yet.');
        else card.table([
            {label: 'Hero', width: nameWidth, align: 'left'}, {label: 'Damage\ndealt', width: 95}, {label: 'Damage\ntaken', width: 95},
            {label: 'Healing\ngiven', width: 95}, {label: 'Hit rate', width: 120}, {label: 'Critical\nhits', width: 85},
            {label: 'Foes\ndefeated', width: 100}, {label: 'Times\ndowned', width: 90}, {label: 'Death\nsaves ✓ / ✗', width: 120},
        ], rows.map(row => Object.assign([row.name, number(row.dealt), number(row.taken), number(row.healing),
            row.attacks ? `${percent(row.hit_rate)} ${row.hits}/${row.attacks}` : '–', number(row.critical), number(row.foes),
            number(row.downed), row.death_saves[0] || row.death_saves[1] ? `${row.death_saves[0]} / ${row.death_saves[1]}` : '– / –'],
        {colors: [heroColor(row.id)]})));
        /* Damage dealt per session (all sessions only) and Hits and misses side by side, half width each,
         * with one legend: the heroes' colours and the bar patterns. Hits and misses has one bar per
         * hero with attacks, in legend order: critical hits (vertical stripes), other hits (solid),
         * misses (cross-hatched), each in the hero's colour; the counts are on the right. */
        const attackers = rows.filter(row => row.attacks);
        const showSessions = !session && data.sessions.length > 0;
        if (showSessions || attackers.length) {
            const defs = card.add(element('defs'));
            const half = (W - 2 * PAD - 40) / 2, left = PAD, right = PAD + half + 40;
            card.y += 56;
            const titleY = card.y, top = titleY + 26, height = 220;
            if (showSessions) card.text(left, titleY, 'Damage dealt per session', {size: 22, weight: 700, color: C.accent, font: SERIF});
            if (attackers.length) card.text(showSessions ? right : left, titleY, 'Hits and misses', {size: 22, weight: 700, color: C.accent, font: SERIF});
            if (showSessions) {
                const values = data.sessions.map(day => (data.per_session[day]?.party || []).map(row => row.dealt));
                const max = niceMax(Math.max(10, ...values.flat()));
                for (let index = 0; index <= 5; index += 1) {
                    const y = top + height - height * index / 5;
                    card.add(element('line', {x1: left + 44, x2: left + half, y1: y, y2: y, stroke: C.line}));
                    card.text(left + 36, y + 5, number(Math.round(max * index / 5)), {size: 13, color: C.muted, anchor: 'end'});
                }
                const heroes = data.party;
                const slot = (half - 54) / data.sessions.length, bar = Math.min(22, (slot - 14) / Math.max(1, heroes.length));
                data.sessions.forEach((day, index) => {
                    const start = left + 54 + index * slot + (slot - bar * heroes.length) / 2;
                    (data.per_session[day]?.party || []).forEach((row, hero) => {
                        const value = height * row.dealt / max;
                        card.rect(start + hero * bar, top + height - value, bar - 3, value, heroColor(row.id), 3);
                    });
                    card.text(left + 54 + index * slot + slot / 2, top + height + 22, `S${index + 1}`, {size: 14, color: C.muted, anchor: 'middle'});
                });
            }
            if (attackers.length) {
                const x0 = showSessions ? right : left, width = showSessions ? half : W - 2 * PAD;
                const most = Math.max(...attackers.map(row => row.attacks));
                const barWidth = width - 162;
                // The bars share the session chart's height: one equal slot per hero, the bar centred in it.
                const step = height / attackers.length, barHeight = Math.min(28, Math.max(10, step * 0.6));
                attackers.forEach((row, index) => {
                    const color = heroColor(row.id), y = top + index * step + (step - barHeight) / 2;
                    const crits = barWidth * row.critical / most, plain = barWidth * (row.hits - row.critical) / most;
                    const misses = barWidth * row.misses / most;
                    if (crits) card.add(element('rect', {x: x0, y, width: crits, height: barHeight, rx: 4,
                        fill: `url(#${pattern(defs, 'critical', index, color)})`, stroke: color, 'stroke-width': 1}));
                    if (plain) card.rect(x0 + crits, y, plain, barHeight, color, 4);
                    if (misses) card.add(element('rect', {x: x0 + crits + plain, y, width: misses, height: barHeight, rx: 4,
                        fill: `url(#${pattern(defs, 'miss', index, color)})`, stroke: color, 'stroke-width': 1}));
                    card.text(x0 + width, y + barHeight * 0.7, `${row.hits}${row.critical ? ` (${row.critical} crit)` : ''} / ${row.misses}`,
                        {size: 16, color: C.text, anchor: 'end', weight: 600});
                });
                card.text(x0 + width, top + height + 22, 'hits (critical) / misses', {size: 13, color: C.muted, anchor: 'end'});
            }
            card.y = top + height + 22;
            card.legend(data.party.map(row => ({color: heroColor(row.id), label: row.name})));
            card.y += 26;
            const keys = [['critical', 'Critical hits'], [null, 'Hits'], ['miss', 'Misses']];
            let x = PAD;
            for (const [kind, label] of keys) {
                card.add(element('rect', {x, y: card.y - 13, width: 16, height: 16, rx: 3, stroke: C.muted,
                    fill: kind ? `url(#${pattern(defs, kind, 'key', C.muted)})` : C.muted}));
                card.text(x + 24, card.y, label, {size: 16, color: C.muted});
                x += 48 + measure(label, 16);
            }
        }
        return card.finish(rows.map(row => `${row.name}: ${number(row.dealt)} damage dealt, ${row.hits} hits ` +
            `(${row.critical} critical), ${row.misses} misses`).join('; ') || 'No heroes.');
    }

    function encounterCard(report) {
        const card = new Card('Encounter report');
        card.header(`${data.campaign_name || ''} · ${sessionsSpan(report.sessions)} · ${report.setup ? `setup “${setupLabel(report.setup)}”` : 'live encounter'}`,
            setupLabel(report.setup));
        const downed = report.downed;
        card.tiles([
            {label: 'Duration', value: report.rounds ? plural(report.rounds, 'round') : '–',
                note: report.minutes === null ? 'one log entry' : `${number(report.minutes)} min, first to last log entry`},
            {label: 'Damage dealt / taken', value: `${number(report.dealt)} / ${number(report.taken)}`, note: 'by the party / by the party’s foes'},
            {label: 'Foes defeated', value: `${number(report.foes)} of ${number(report.foes_total)}`,
                note: `${number(report.xp)} XP${report.last_foe ? ` · last: ${report.last_foe.name}, by ${report.last_foe.by}` : ''}`},
            {label: 'Heroes downed', value: number(downed.length),
                note: downed.length ? `${downed.map(hero => hero.name).join(', ')}${downed.every(hero => hero.recovered) ? ' · all recovered' : ''}` : 'nobody went down'},
        ], 2);
        if (report.race.length) {
            card.section('Damage race by round');
            const top = card.y + 16, height = 230, points = [{round: 0, party: 0, foes: 0}, ...report.race];
            const max = niceMax(Math.max(10, ...points.map(point => Math.max(point.party, point.foes))));
            axis(card, top, height, max);
            const step = (W - 2 * PAD - 90) / Math.max(1, points.length - 1);
            const path = key => points.map((point, index) => `${index ? 'L' : 'M'}${(PAD + 80 + index * step).toFixed(1)},${(top + height - height * point[key] / max).toFixed(1)}`).join(' ');
            card.add(element('path', {d: path('party'), fill: 'none', stroke: C.party, 'stroke-width': 4, 'stroke-linejoin': 'round'}));
            card.add(element('path', {d: path('foes'), fill: 'none', stroke: C.foes, 'stroke-width': 4, 'stroke-linejoin': 'round', 'stroke-dasharray': '10 6'}));
            points.forEach((point, index) => card.text(PAD + 80 + index * step, top + height + 24, index ? `R${point.round}` : 'Start',
                {size: 14, color: C.muted, anchor: 'middle'}));
            card.y = top + height + 24;
            card.legend([{color: C.party, label: 'Party'}, {color: C.foes, label: 'Foes'}]);
        }
        if (report.moments.length) {
            card.section('Key moments');
            for (const moment of report.moments) {
                card.y += 30;
                card.text(PAD, card.y, moment.round ? `Round ${moment.round}` : '–', {size: 16, weight: 600, color: C.accent});
                card.text(PAD + 120, card.y, moment.text, {size: 18, max: W - 2 * PAD - 120});
            }
            if (report.more_moments) { card.y += 28; card.text(PAD + 120, card.y, `…and ${number(report.more_moments)} more`, {size: 16, color: C.muted}); }
        }
        if (report.who_hit_whom.length) {
            card.section('Who hit whom');
            const kinds = report.kinds.slice(0, 6), more = report.kinds.length > 6;
            const heroWidth = Math.min(300, Math.max(180, ...report.who_hit_whom.map(row => measure(row.hero, 17, 600) + 40)));
            card.table([{label: 'Hero → foe', width: heroWidth, align: 'left'}, ...kinds.map(kind => ({label: kind.length > 14 ? `${kind.slice(0, 13)}…` : kind, width: 120})),
                ...(more ? [{label: 'Others', width: 110}] : []), {label: 'Total', width: 110}],
            report.who_hit_whom.map(row => Object.assign([row.hero, ...row.damage.slice(0, 6).map(value => value ? number(value) : '–'),
                ...(more ? [number(row.damage.slice(6).reduce((sum, value) => sum + value, 0))] : []), number(row.total)],
            {colors: [heroColor(row.hero_id)]})));
        }
        return card.finish(`${setupLabel(report.setup)}: ${report.rounds} rounds, ${number(report.dealt)} damage dealt and ${number(report.taken)} taken, ` +
            `${report.foes} of ${report.foes_total} foes defeated, ${downed.length} heroes downed.`);
    }

    // SG-TODO-045: captured and turned foes earn XP too; say how many of the defeated they are.
    function overcome(foes) {
        const parts = [];
        if (foes.captured) parts.push(`${number(foes.captured)} captured`);
        if (foes.turned) parts.push(`${number(foes.turned)} turned`);
        return parts.length ? 'incl. ' + parts.join(', ') : '';
    }

    function foesCard() {
        const foes = data.foes;
        const card = new Card('Foes defeated and XP');
        card.header(`${data.campaign_name || ''} · whole party`, 'Foes defeated and XP');
        card.tiles([
            {label: 'Foes defeated', value: number(foes.defeated), note: overcome(foes) || plural(foes.kinds, 'kind') + ' of creature'},
            {label: 'Total XP', value: number(foes.xp), note: 'from the statblocks’ challenge ratings'},
            {label: 'XP unknown', value: number(foes.xp_unknown), note: 'no statblock or challenge rating'},
        ]);
        if (!foes.creatures.length) card.empty('No foes defeated yet.');
        else card.table([{label: 'Creature', width: 260, align: 'left'}, {label: 'XP from', width: 190, align: 'left', plain: true},
            {label: 'CR', width: 80}, {label: 'XP each', width: 150}, {label: 'Defeated', width: 110}, {label: 'XP total', width: 120}],
        foes.creatures.map(kind => [kind.creature, kind.source || (kind.xp_each === null ? 'no statblock' : ''), kind.cr || '–',
            kind.xp_each === null ? 'unknown' : number(kind.xp_each) + (kind.lair_xp ? ' (lair)' : ''), number(kind.defeated),
            kind.xp_total === null ? '–' : number(kind.xp_total)]),
        {footer: ['Total', '', '', '', number(foes.defeated), number(foes.xp)]});
        if (foes.sessions.length) {
            card.section('XP per session');
            const highest = Math.max(1, ...foes.sessions.map(session => session.xp));
            for (const session of foes.sessions) {
                card.y += 14;
                card.text(PAD, card.y + 20, `${sessionLabel(session.session)} · ${dateLabel(session.session)}`, {size: 16, weight: 600, max: 290});
                card.rect(PAD + 300, card.y + 4, Math.max(3, (W - 2 * PAD - 560) * session.xp / highest), 22, C.accent, 4);
                card.text(W - PAD, card.y + 20, `${number(session.xp)} XP · ${plural(session.defeated, 'foe')}`, {size: 16, color: C.muted, anchor: 'end'});
                card.y += 26;
            }
        }
        card.y += 8;
        card.lines(PAD, 'A foe counts when the activity log records it as dead and it is still dead; each creature counts once. ' +
            'Lair XP counts when the encounter’s lair belongs to the monster.', W - 2 * PAD, {size: 15, color: C.muted});
        return card.finish(`${number(foes.defeated)} foes defeated, ${number(foes.xp)} XP, ${number(foes.xp_unknown)} with unknown XP.`);
    }

    /* ---- Page -------------------------------------------------------------------------- */

    function draw(view) {
        const figure = $(`${view}Card`);
        if (!figure || !data) return;
        let svg;
        if (view === 'recap') svg = recapCard();
        else if (view === 'awards') svg = awardsCard($('awardsSession').value);
        else if (view === 'party') svg = partyCard($('partySession').value);
        else if (view === 'encounter') {
            const report = data.encounters[Number($('encounterSetup').value)];
            if (!report) { figure.replaceChildren(); $('encounterEmpty').hidden = false; sync(); return; }
            $('encounterEmpty').hidden = true;
            svg = encounterCard(report);
        } else svg = foesCard();
        figure.replaceChildren(svg);
        sync();
    }

    function options(select, items) {
        const chosen = select.value;
        select.replaceChildren(...items.map(([value, text]) => {
            const option = document.createElement('option');
            option.value = value;
            option.textContent = text;
            return option;
        }));
        if (items.some(([value]) => value === chosen)) select.value = chosen;
    }

    function show(view) {
        for (const name of VIEWS) {
            $(`${name}View`).hidden = name !== view;
            $(`${name}Tab`).setAttribute('aria-selected', String(name === view));
        }
        draw(view);
    }

    function render(payload) {
        data = payload;
        $('insightsCampaign').textContent = data.campaign_name || '';
        const sessions = [['', 'All sessions'], ...data.sessions.slice().reverse().map(day => [day, `${sessionLabel(day)} · ${dateLabel(day)}`])];
        options($('awardsSession'), sessions);
        options($('partySession'), sessions);
        options($('encounterSetup'), data.encounters.map((report, index) => [String(index),
            `${setupLabel(report.setup)} · ${sessionsSpan(report.sessions)}`]));
        displayed(data.display_insight);
        $('insightsViews').hidden = false;
        show(VIEWS.find(view => $(`${view}Tab`).getAttribute('aria-selected') === 'true') || 'recap');
    }

    /* What the Client Display shows now: {image, title} or null. */
    let shown = null;
    function displayed(insight) {
        shown = insight || null;
        $('insightsDisplayState').textContent = insight
            ? `Shown on the players' display: ${insight.title}.` : "Not shown on the players' display.";
    }

    const TITLES = {recap: 'Campaign recap', awards: 'Session awards', party: 'Party performance',
        encounter: 'Encounter report', foes: 'Foes defeated and XP'};

    function filename(view) {
        const slug = value => String(value || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
        return `${slug(data.campaign_name) || 'campaign'}-${view}.png`;
    }

    /* The card as a PNG blob at twice its size: the SVG drawn on a canvas. */
    async function png(view) {
        const svg = $(`${view}Card`)?.querySelector('svg');
        if (!svg) throw new Error('there is no card to show');
        const width = Number(svg.getAttribute('width')), height = Number(svg.getAttribute('height'));
        const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(svg)], {type: 'image/svg+xml'}));
        try {
            const image = new Image();
            await new Promise((resolve, reject) => { image.onload = resolve; image.onerror = reject; image.src = url; });
            const canvas = document.createElement('canvas');
            canvas.width = width * 2;
            canvas.height = height * 2;
            const context = canvas.getContext('2d');
            context.scale(2, 2);
            context.drawImage(image, 0, 0, width, height);
            const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
            if (!blob) throw new Error('the browser could not create the image');
            return blob;
        } finally {
            URL.revokeObjectURL(url);
        }
    }

    async function download(view) {
        const status = $('insightsStatus');
        try {
            const blob = await png(view);
            const link = document.createElement('a');
            link.href = URL.createObjectURL(blob);
            link.download = filename(view);
            document.body.append(link);
            link.click();
            link.remove();
            setTimeout(() => URL.revokeObjectURL(link.href), 1000);
            status.textContent = `Downloaded ${link.download}.`;
        } catch (error) {
            status.textContent = `The image could not be created: ${error?.message || 'unknown error'}`;
        }
    }

    async function request(method, body) {
        let response;
        try {
            response = await fetch(`/api/campaigns/${encodeURIComponent(data.campaign_id)}/display-insight`,
                {method, body, credentials: 'same-origin'});
        } catch {
            throw new Error('Connection to the server was lost.');
        }
        let payload = null;
        try { payload = await response.json(); } catch { payload = null; }
        if (!response.ok) throw new Error(typeof payload?.detail === 'string' ? payload.detail : `Request failed (${response.status})`);
        return payload;
    }

    /* The players' display follows the modal: the card on screen is uploaded (shortly after the last
     * change, so quick clicking sends only the final card) and taken off when the modal closes. A
     * late upload that finishes after closing is taken off again. */
    let isOpen = false, timer = null, generation = 0;
    const currentView = () => VIEWS.find(view => $(`${view}Tab`).getAttribute('aria-selected') === 'true') || 'recap';

    function sync() {
        if (!isOpen || !data) return;
        clearTimeout(timer);
        timer = setTimeout(push, 250);
    }

    async function push() {
        const mine = ++generation, view = currentView();
        const status = $('insightsStatus');
        try {
            if (!$(`${view}Card`)?.querySelector('svg')) {
                if (shown) displayed((await request('DELETE')).display_insight);
                return;
            }
            const form = new FormData();
            form.append('image', await png(view), filename(view));
            form.append('title', TITLES[view]);
            if (mine !== generation || !isOpen) return;
            const payload = await request('POST', form);
            if (!isOpen) { await request('DELETE'); displayed(null); return; }
            if (mine === generation) displayed(payload.display_insight);
        } catch (error) {
            status.textContent = `The players' display could not be updated: ${error?.message || 'unknown error'}`;
        }
    }

    async function takeOff() {
        clearTimeout(timer);
        generation += 1;
        if (!data) return;
        try {
            displayed((await request('DELETE')).display_insight);
        } catch (error) {
            $('insightsStatus').textContent = `The card could not be taken off the players' display: ${error?.message || 'unknown error'}`;
        }
    }

    let opener = null;

    /* Closing the modal also takes the card off the players' displays. */
    function close() {
        isOpen = false;
        $('campaignInsightsModal').hidden = true;
        opener?.focus?.();
        takeOff();
    }

    async function open(campaign) {
        const status = $('insightsStatus');
        opener = document.activeElement;
        data = null;
        $('insightsViews').hidden = true;
        $('insightsCampaign').textContent = campaign?.name || '';
        displayed(null);
        isOpen = true;
        $('campaignInsightsModal').hidden = false;
        $('closeCampaignInsights').focus();
        if (!campaign?.id) {
            status.textContent = 'There is no active campaign.';
            return;
        }
        status.textContent = 'Loading…';
        try {
            let response;
            try {
                response = await fetch(`/api/campaigns/${encodeURIComponent(campaign.id)}/insights`,
                    {credentials: 'same-origin', cache: 'no-store'});
            } catch {
                throw new Error('Connection to the server was lost.');
            }
            if (!response.ok) {
                let detail = null;
                try { detail = (await response.json())?.detail; } catch { detail = null; }
                throw new Error(typeof detail === 'string' ? detail : `Request failed (${response.status})`);
            }
            render(await response.json());
            status.textContent = '';
        } catch (error) {
            status.textContent = `Campaign insights could not be loaded: ${error.message}`;
        }
    }

    /* Closing or reloading the Admin page takes the card off the players' displays, like closing the
     * modal. navigator.sendBeacon is made for requests sent while a page closes (Firefox drops a
     * keepalive fetch when a tab closes); a keepalive DELETE is the fallback. A page restored from
     * the browser's back/forward cache with the modal open shows its card again. */
    function leavePage() {
        if (!data || (!shown && !isOpen)) return;
        clearTimeout(timer);
        generation += 1;
        const url = `/api/campaigns/${encodeURIComponent(data.campaign_id)}/display-insight`;
        let sent = false;
        try { sent = navigator.sendBeacon?.(url + '/hide') === true; } catch { sent = false; }
        if (!sent) {
            try {
                fetch(url, {method: 'DELETE', credentials: 'same-origin', keepalive: true}).catch(() => {});
            } catch { /* The page is going away; nothing else to do. */ }
        }
        shown = null;
    }

    function start() {
        const button = $('openCampaignInsights');
        if (!button || !$('campaignInsightsModal')) return;
        window.addEventListener('pagehide', leavePage);
        window.addEventListener('pageshow', event => { if (event.persisted && isOpen) sync(); });
        button.addEventListener('click', () => open(typeof activeCampaign === 'function' ? activeCampaign() : null));
        $('closeCampaignInsights').addEventListener('click', close);
        // On the document: focus can leave the modal (a button is disabled while a card uploads).
        document.addEventListener('keydown', event => {
            if (event.key === 'Escape' && !$('campaignInsightsModal').hidden) { event.preventDefault(); close(); }
        });
        for (const view of VIEWS) {
            $(`${view}Tab`).addEventListener('click', () => show(view));
            $(`${view}Download`).addEventListener('click', () => download(view));
        }
        $('awardsSession').addEventListener('change', () => draw('awards'));
        $('partySession').addEventListener('change', () => draw('party'));
        $('encounterSetup').addEventListener('change', () => draw('encounter'));
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
    window.scryingCampaignInsights = {open, close, render, show, download, png,
        sessionLabel, dateLabel, wrap, cards: {recapCard, awardsCard, partyCard, encounterCard, foesCard}};
})();
